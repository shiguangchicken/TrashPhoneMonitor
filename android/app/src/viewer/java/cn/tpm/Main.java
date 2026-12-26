package cn.tpm;
import android.os.*;
import android.media.*;
import android.view.*;
import android.view.inputmethod.InputMethodManager;
import android.widget.*;
import java.io.*;
import java.net.*;
import java.security.*;
import java.security.cert.*;
import java.util.*;
import javax.net.ssl.*;

public class Main extends Screen {
    EditText host,code;
    TextView state;
    SurfaceView video;
    boolean portrait=true;
    void layoutPreview(){
        int width=root.getWidth()-root.getPaddingLeft()-root.getPaddingRight();
        if(width<1)return;
        int available=Math.max(dp(180),getResources().getDisplayMetrics().heightPixels*42/100);
        double ratio=portrait?9.0/16:16.0/9;
        int w=Math.min(width,(int)(available*ratio)),h=(int)(w/ratio);
        LinearLayout.LayoutParams params=(LinearLayout.LayoutParams)video.getLayoutParams();
        if(params.width!=w||params.height!=h){
            params.width=w;params.height=h;params.gravity=Gravity.CENTER_HORIZONTAL;
            video.setLayoutParams(params);
        }
    }
    volatile Session active;
    volatile char motion='S',record=0;
    public void onCreate(Bundle b){
        super.onCreate(b);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_SECURE);
        label("云台遥控",26);
        host=new EditText(this);host.setHint("相机端 IP 或 VPN 地址");host.setSingleLine();
        host.setText(getPreferences(0).getString("host",""));root.addView(host);
        code=new EditText(this);code.setHint("粘贴配对密钥");code.setSingleLine();
        code.setInputType(129);root.addView(code);
        button("连接 / 断开",v->connect());
        state=label("未连接",15);
        video=new SurfaceView(this);
        root.addView(video,dp(180),dp(320));
        root.addOnLayoutChangeListener((v,l,t,r,bottom,ol,ot,or,ob)->layoutPreview());
        video.getHolder().addCallback(new SurfaceHolder.Callback(){
            public void surfaceCreated(SurfaceHolder h){}
            public void surfaceChanged(SurfaceHolder h,int f,int w,int height){}
            public void surfaceDestroyed(SurfaceHolder h){disconnect();}
        });
        LinearLayout row=new LinearLayout(this);root.addView(row);
        for(int i=0;i<4;i++){
            char cmd="LUDR".charAt(i);
            Button dir=new Button(this);dir.setText(new String[]{"左","上","下","右"}[i]);
            row.addView(dir,new LinearLayout.LayoutParams(0,dp(62),1));
            dir.setOnTouchListener((v,e)->{
                if(e.getActionMasked()==MotionEvent.ACTION_DOWN&&active!=null){
                    v.getParent().requestDisallowInterceptTouchEvent(true);motion=cmd;v.setPressed(true);
                }else if(e.getActionMasked()!=MotionEvent.ACTION_MOVE){
                    motion='S';v.setPressed(false);v.getParent().requestDisallowInterceptTouchEvent(false);
                }
                return true;
            });
        }
        label("按住连续转动，松开停止。翻过半圈后可手动旋转画面。",14);
        button("开始 / 恢复相机端录像",v->{if(active!=null)record='1';});
        button("暂停相机端录像",v->{if(active!=null)record='0';});
        button("画面旋转 180°",v->video.setRotation((video.getRotation()+180)%360));
    }
    protected void onPause(){motion='S';super.onPause();}
    protected void onStop(){disconnect();super.onStop();}
    void disconnect(){
        Session s=active;active=null;motion='S';record=0;
        if(s!=null){new Thread(s::close).start();state.setText("已断开");}
        getWindow().clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
    }
    void connect(){
        if(active!=null){disconnect();return;}
        String address=host.getText().toString().trim(),key=code.getText().toString().trim();
        if(address.isEmpty()||!key.matches("[A-Za-z0-9_-]{22}[.][A-Za-z0-9_-]{22}")){
            state.setText("请填写地址和完整配对密钥");return;
        }
        getSystemService(InputMethodManager.class).hideSoftInputFromWindow(code.getWindowToken(),0);
        getPreferences(0).edit().putString("host",address).apply();
        state.setText("正在验证相机…");getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        active=new Session(address,key);new Thread(active).start();
    }
    final class Session implements Runnable {
        String address;
        byte[] pin,secret;
        volatile Socket socket;
        volatile long tick;
        Session(String addr,String key){
            address=addr;pin=Base64.getUrlDecoder().decode(key.substring(0,22));
            secret=Base64.getUrlDecoder().decode(key.substring(23));
        }
        void close(){try{if(socket!=null)socket.close();}catch(Exception ignored){}}
        void transmit(DataOutputStream out){
            try{
                while(active==this){
                    char command=record;if(command!=0)record=0;
                    out.writeLong(tick);out.writeByte(command==0?motion:command);out.flush();
                    SystemClock.sleep(100);
                }
            }catch(IOException ignored){close();}
        }
        SSLSocket secure()throws Exception{
            SSLContext tls=SSLContext.getInstance("TLS");
            tls.init(null,new TrustManager[]{new X509TrustManager(){
                public void checkClientTrusted(X509Certificate[] x,String s)throws CertificateException{throw new CertificateException();}
                public X509Certificate[] getAcceptedIssuers(){return new X509Certificate[0];}
                public void checkServerTrusted(X509Certificate[] chain,String auth)throws CertificateException{
                    try{
                        if(chain==null||chain.length==0||!MessageDigest.isEqual(pin,Wire.pin(chain[0].getPublicKey())))
                            throw new CertificateException("密钥不匹配");
                    }catch(GeneralSecurityException e){throw new CertificateException(e);}
                }
            }},null);
            SSLSocket ssl=(SSLSocket)tls.getSocketFactory().createSocket();socket=ssl;
            if(active!=this)throw new EOFException();
            ssl.setTcpNoDelay(true);ssl.setSoTimeout(6000);
            ssl.connect(new InetSocketAddress(address,Wire.PORT),6000);ssl.startHandshake();return ssl;
        }
        public void run(){
            MediaCodec decoder=null;
            String message="连接中断，请重新连接";
            try{
                SSLSocket ssl=secure();
                DataOutputStream out=new DataOutputStream(ssl.getOutputStream());out.write(secret);out.flush();
                DataInputStream in=new DataInputStream(new BufferedInputStream(ssl.getInputStream()));
                if(in.read()!=1)throw new IOException("认证失败");
                new Thread(()->transmit(out)).start();
                int rotation=90;
                MediaCodec.BufferInfo info=new MediaCodec.BufferInfo();
                while(active==this){
                    int type=in.readUnsignedByte();byte[] bytes=Wire.read(in);
                    if(type==Wire.STATE){
                        String[] parts=new String(bytes,"UTF-8").split(" ",2);tick=Long.parseLong(parts[0]);
                        ui.post(()->{if(active==this)state.setText(parts[1]);});continue;
                    }
                    if(type==Wire.ROTATION){
                        if(bytes.length!=1||bytes[0]<0||bytes[0]>3)throw new IOException("无效的画面角度");
                        rotation=bytes[0]*90;
                        boolean vertical=(rotation%180!=0);
                        ui.post(()->{if(active==this){portrait=vertical;layoutPreview();}});
                        continue;
                    }
                    if(type==Wire.CONFIG){
                        decoder=MediaCodec.createDecoderByType("video/avc");
                        MediaFormat fmt=MediaFormat.createVideoFormat("video/avc",1280,720);
                        fmt.setInteger(MediaFormat.KEY_ROTATION,rotation);
                        decoder.configure(fmt,video.getHolder().getSurface(),null,0);decoder.start();
                    }
                    if(decoder==null)throw new IOException("缺少编码信息");
                    int i=decoder.dequeueInputBuffer(100000);
                    if(i<0)throw new IOException("解码超时");
                    decoder.getInputBuffer(i).put(bytes);
                    decoder.queueInputBuffer(i,0,bytes.length,System.nanoTime()/1000,type==Wire.CONFIG?MediaCodec.BUFFER_FLAG_CODEC_CONFIG:0);
                    while(true){
                        int j=decoder.dequeueOutputBuffer(info,1000);
                        if(j==MediaCodec.INFO_TRY_AGAIN_LATER)break;
                        if(j>=0)decoder.releaseOutputBuffer(j,true);
                    }
                }
            }catch(Exception e){message="连接失败或中断 · "+e.getClass().getSimpleName();}
            finally{
                close();if(decoder!=null)decoder.release();
                String msg=message;ui.post(()->{if(active==this){disconnect();state.setText(msg);}});
            }
        }
    }
}
