package cn.tpm;
import android.os.SystemClock;
import android.bluetooth.*;
import java.io.*;
import java.net.*;
import java.util.*;
import java.security.MessageDigest;
import java.util.concurrent.*;
import javax.net.ssl.*;

final class Relay implements Runnable {
    final Monitor owner;
    final String mac;
    final byte[] secret;
    final BlockingQueue<byte[]> video=new ArrayBlockingQueue<>(20);
    volatile boolean stopped,online,linked;
    volatile SSLServerSocket server;
    volatile SSLSocket peer;
    volatile BluetoothSocket motor;
    volatile String error="";
    volatile byte[] config;
    volatile int rotation=90;
    private boolean waitingKey=true;
    volatile char motion='S';
    volatile long until;
    Relay(Monitor m,String address){owner=m;mac=address;secret=Identity.secret(m);}
    static void close(Closeable c){try{if(c!=null)c.close();}catch(Exception ignored){}}
    void stop(){
        stopped=true;online=false;until=0;
        close(server);close(peer);close(motor);
    }
    void frame(byte[] bytes){
        if(!online)return;
        if(bytes[0]==Wire.KEY)waitingKey=false;
        if(!waitingKey&&!video.offer(bytes)){video.clear();waitingKey=true;}
    }
    static boolean local(InetAddress address){
        byte[] a=address.getAddress();
        return address.isLoopbackAddress() || address.isSiteLocalAddress()
            || (a.length==4 && a[0]==100 && (a[1]&0xc0)==0x40);
    }
    public void run(){
        if(mac!=null)new Thread(this::bluetooth,"pan-link").start();
        try(SSLServerSocket listen=Identity.listen()){
            server=listen;
            while(!stopped){
                try(SSLSocket socket=(SSLSocket)listen.accept()){
                    peer=socket;if(stopped)break;
                    if(!local(socket.getInetAddress()))continue;
                    socket.setSoTimeout(5000);socket.setTcpNoDelay(true);socket.startHandshake();
                    DataInputStream in=new DataInputStream(socket.getInputStream());
                    byte[] received=new byte[16];in.readFully(received);
                    if(!MessageDigest.isEqual(secret,received))continue;
                    DataOutputStream out=new DataOutputStream(new BufferedOutputStream(socket.getOutputStream()));
                    out.writeByte(1);out.flush();
                    video.clear();online=true;
                    Thread reader=new Thread(()->commands(socket,in),"commands");reader.start();
                    try{
                        boolean synced=false;
                        long stateAt=0;
                        while(!stopped&&!socket.isClosed()){
                            long now=SystemClock.elapsedRealtime();
                            if(now>=stateAt){
                                Wire.send(out,Wire.STATE,(now+" "+owner.summary()).getBytes("UTF-8"));
                                stateAt=now+200;
                            }
                            byte[] packet=video.poll(70,TimeUnit.MILLISECONDS);
                            if(packet==null||config==null)continue;
                            if(packet[0]==Wire.KEY){
                                if(!synced){
                                    Wire.send(out,Wire.ROTATION,new byte[]{(byte)(rotation/90)});
                                    Wire.send(out,Wire.CONFIG,config);
                                }
                                synced=true;
                            }
                            if(synced){out.write(packet);out.flush();}
                        }
                    }finally{close(socket);reader.join();}
                }catch(Exception e){if(!stopped)SystemClock.sleep(300);}
                finally{online=false;until=0;peer=null;}
            }
        }catch(Exception e){if(!stopped)error="监听失败 "+e.getClass().getSimpleName();}
    }
    void commands(SSLSocket socket,DataInputStream in){
        try{
            while(!stopped){
                long tick=in.readLong();char cmd=(char)in.readUnsignedByte();
                long now=SystemClock.elapsedRealtime();
                if(cmd=='S'){until=0;continue;}
                if(tick>now||now-tick>800)continue;
                if(cmd=='1'||cmd=='0')owner.requested=cmd=='1';
                if("LRUD".indexOf(cmd)>=0&&linked){motion=cmd;until=now+320;}
            }
        }catch(IOException ignored){}finally{until=0;close(socket);}
    }
    void bluetooth(){
        try{
            BluetoothDevice device=owner.getSystemService(BluetoothManager.class).getAdapter().getRemoteDevice(mac);
            try(BluetoothSocket socket=device.createRfcommSocketToServiceRecord(UUID.fromString("00001101-0000-1000-8000-00805F9B34FB"))){
                motor=socket;if(stopped)return;
                socket.connect();linked=true;
                OutputStream out=socket.getOutputStream();
                while(!stopped){
                    out.write(SystemClock.elapsedRealtime()<until?motion:'S');out.flush();
                    SystemClock.sleep(80);
                }
            }
        }catch(SecurityException e){if(!stopped)error="请检查蓝牙连接权限";}
        catch(Exception e){if(!stopped)error="蓝牙未连通";}
        finally{linked=false;}
    }
}
