package cn.tpm;
import android.os.*;
import android.content.*;
import android.view.*;
import android.widget.*;
import android.bluetooth.*;
import java.net.*;
import java.util.*;
import static android.Manifest.permission.*;
import static android.content.pm.PackageManager.PERMISSION_GRANTED;

public class Main extends Screen {
    TextView state,identity,addresses;
    String mac;
    boolean show;
    final Runnable refresh=new Runnable(){public void run(){
        state.setText(Monitor.status+"\n"+(mac==null?"仅视频模式":"已选择云台  "+mac));
        ui.postDelayed(this,1000);
    }};
    public void onCreate(Bundle b){
        super.onCreate(b);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_SECURE);
        label("云台相机",28);
        state=label("",16);
        button("启动监控和循环录像",v->start());
        button("停止监控",v->stopService(new Intent(this,Monitor.class)));
        button("选择已配对的蓝牙云台",v->select());
        label("局域网或 VPN 地址",18);
        addresses=label("",16);addresses.setTextIsSelectable(true);
        button("显示 / 隐藏配对密钥",v->{
            show=!show;
            try{identity.setText(show?Identity.code(this):"");}catch(Exception e){identity.setText(e.toString());}
        });
        identity=label("",16);identity.setTextIsSelectable(true);
        button("查看已完成的录像",v->listClips());
        button("吊销密钥并停止",v->{
            stopService(new Intent(this,Monitor.class));
            getSharedPreferences("auth",0).edit().clear().apply();identity.setText("");show=false;
        });
        label("竖放手机，充电口向下，后摄朝外。启动后可锁屏。默认无声录像，约 5 分钟一段，最多约 8 GiB。空间不足时删除最早的本应用录像。卸载将删除录像。\n只向信任的遥控端提供密钥。",14);
    }
    void listClips(){
        java.io.File rootDir=new java.io.File(getExternalFilesDir(Environment.DIRECTORY_MOVIES),"TPM");
        java.io.File[] clips=rootDir.listFiles((dir,n)->n.startsWith("clip-")&&n.endsWith(".mp4"));
        if(clips==null||clips.length==0){Toast.makeText(this,"还没有已完成的录像",Toast.LENGTH_LONG).show();return;}
        Arrays.sort(clips,Comparator.comparing(java.io.File::getName).reversed());
        String[] names=new String[clips.length];
        for(int i=0;i<clips.length;i++)names[i]=java.text.DateFormat.getDateTimeInstance().format(new Date(clips[i].lastModified()));
        new android.app.AlertDialog.Builder(this).setTitle("录像结束时间").setItems(names,(d,i)->{
            VideoView video=new VideoView(this);
            android.app.AlertDialog box=new android.app.AlertDialog.Builder(this).setView(video).setPositiveButton("关闭",null).create();
            box.setOnDismissListener(ignore->video.stopPlayback());box.show();
            video.setMediaController(new MediaController(this));video.setVideoPath(clips[i].getPath());video.start();
        }).show();
    }
    void refreshAddresses(){
        StringBuilder addr=new StringBuilder();
        try {
            for(NetworkInterface n:Collections.list(NetworkInterface.getNetworkInterfaces()))
                for(InetAddress a:Collections.list(n.getInetAddresses()))
                    if(!a.isLoopbackAddress()&&a instanceof Inet4Address)addr.append(n.getName()+"  "+a.getHostAddress()+"\n");
        }catch(Exception ignored){}
        if(addr.length()==0){
            android.net.ConnectivityManager cm=getSystemService(android.net.ConnectivityManager.class);
            for(android.net.Network n:cm.getAllNetworks()){
                android.net.LinkProperties lp=cm.getLinkProperties(n);
                if(lp==null)continue;
                for(android.net.LinkAddress la:lp.getLinkAddresses())
                    if(la.getAddress() instanceof Inet4Address)
                        addr.append(lp.getInterfaceName()+"  "+la.getAddress().getHostAddress()+"\n");
            }
        }
        addresses.setText(addr.length()==0?"请连接 Wi-Fi，或在 VPN 中查看本机地址":addr.toString().trim());
    }
    void start(){
        if(checkSelfPermission(CAMERA)!=PERMISSION_GRANTED || (Build.VERSION.SDK_INT>=33&&checkSelfPermission(POST_NOTIFICATIONS)!=PERMISSION_GRANTED)){
            requestPermissions(Build.VERSION.SDK_INT>=33?new String[]{CAMERA,POST_NOTIFICATIONS}:new String[]{CAMERA},1);return;
        }
        startForegroundService(new Intent(this,Monitor.class).putExtra("mac",mac));
    }
    void select(){
        if(Build.VERSION.SDK_INT>=31&&checkSelfPermission(BLUETOOTH_CONNECT)!=PERMISSION_GRANTED){requestPermissions(new String[]{BLUETOOTH_CONNECT},2);return;}
        BluetoothAdapter a=getSystemService(BluetoothManager.class).getAdapter();
        if(a==null||!a.isEnabled()){Toast.makeText(this,"请先打开蓝牙并在系统配对",Toast.LENGTH_LONG).show();return;}
        List<BluetoothDevice> list=new ArrayList<>(a.getBondedDevices());
        String[] names=new String[list.size()+1];names[0]="仅视频模式";
        for(int i=0;i<list.size();i++)names[i+1]=list.get(i).getName()+"  "+list.get(i).getAddress();
        new android.app.AlertDialog.Builder(this).setTitle("下次启动监控生效").setItems(names,(d,i)->mac=i==0?null:list.get(i-1).getAddress()).show();
    }
    public void onRequestPermissionsResult(int n,String[] p,int[] r){
        super.onRequestPermissionsResult(n,p,r);
        for(int v:r)if(v!=PERMISSION_GRANTED){Toast.makeText(this,"需要所选权限，请授权后重试",Toast.LENGTH_LONG).show();return;}
        if(r.length!=0){if(n==1)start();else select();}
    }
    protected void onResume(){super.onResume();refreshAddresses();ui.post(refresh);}
    protected void onPause(){ui.removeCallbacks(refresh);identity.setText("");show=false;super.onPause();}
}
