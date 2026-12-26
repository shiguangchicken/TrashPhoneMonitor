package cn.tpm;
import android.app.*;
import android.content.*;
import android.content.pm.ServiceInfo;
import android.hardware.camera2.*;
import android.media.*;
import android.os.*;
import android.view.Surface;
import java.nio.*;
import java.io.*;
import java.util.*;

public class Monitor extends Service {
    static volatile String status="尚未启动";
    private HandlerThread thread;
    private Handler worker;
    private PowerManager.WakeLock wake;
    private Relay relay;
    private Rolling files;
    private MediaCodec avc;
    private Surface input;
    private CameraDevice camera;
    private MediaFormat format;
    private volatile boolean done;
    volatile boolean requested=true;
    private volatile String failure="";
    private volatile long lastFrame;
    public IBinder onBind(Intent i){return null;}
    public int onStartCommand(Intent intent,int flags,int id){
        if(thread!=null)return START_NOT_STICKY;
        String mac=intent.getStringExtra("mac");
        NotificationManager nm=getSystemService(NotificationManager.class);
        nm.createNotificationChannel(new NotificationChannel("cam","监控",NotificationManager.IMPORTANCE_LOW));
        PendingIntent open=PendingIntent.getActivity(this,0,new Intent(this,Main.class),PendingIntent.FLAG_IMMUTABLE);
        int type=Build.VERSION.SDK_INT>=30?ServiceInfo.FOREGROUND_SERVICE_TYPE_CAMERA:0;
        if(mac!=null)type|=ServiceInfo.FOREGROUND_SERVICE_TYPE_CONNECTED_DEVICE;
        startForeground(1,new Notification.Builder(this,"cam").setSmallIcon(android.R.drawable.ic_menu_camera)
            .setContentTitle("云台相机正在使用后置摄像头").setContentText("点此查看状态或停止监控")
            .setOngoing(true).setContentIntent(open).build(),type);
        wake=getSystemService(PowerManager.class).newWakeLock(PowerManager.PARTIAL_WAKE_LOCK,"tpm:camera");
        wake.acquire();
        thread=new HandlerThread("capture");thread.start();worker=new Handler(thread.getLooper());
        files=new Rolling(getExternalFilesDir(Environment.DIRECTORY_MOVIES));
        relay=new Relay(this,mac);new Thread(relay,"listener").start();
        lastFrame=SystemClock.elapsedRealtime();status="启动相机…";worker.post(this::start);
        return START_NOT_STICKY;
    }
    String summary(){
        return files.state+" · "+(relay.linked?"云台已连接":"无云台")+" · "+
            getSystemService(BatteryManager.class).getIntProperty(BatteryManager.BATTERY_PROPERTY_CAPACITY)+"% "+relay.error;
    }
    void fail(String msg){
        if(!done){failure=msg;stopSelf();}
    }
    void start(){
        try{
            if(files.recover()>0)relay.error="存在未恢复录像";
            lastFrame=SystemClock.elapsedRealtime();
            CameraManager mgr=getSystemService(CameraManager.class);
            String back=null;
            for(String key:mgr.getCameraIdList()){
                if(Objects.equals(mgr.getCameraCharacteristics(key).get(CameraCharacteristics.LENS_FACING),CameraCharacteristics.LENS_FACING_BACK)){back=key;break;}
            }
            if(back==null)throw new IOException("无后置相机");
            Integer angle=mgr.getCameraCharacteristics(back).get(CameraCharacteristics.SENSOR_ORIENTATION);
            files.rotation=relay.rotation=angle==null?90:angle;
            MediaFormat m=MediaFormat.createVideoFormat("video/avc",1280,720);
            m.setInteger(MediaFormat.KEY_COLOR_FORMAT,MediaCodecInfo.CodecCapabilities.COLOR_FormatSurface);
            m.setInteger(MediaFormat.KEY_BIT_RATE,1500000);
            m.setInteger(MediaFormat.KEY_FRAME_RATE,30);m.setInteger(MediaFormat.KEY_I_FRAME_INTERVAL,2);
            avc=MediaCodec.createEncoderByType("video/avc");
            avc.setCallback(encoded,worker);
            avc.configure(m,null,null,MediaCodec.CONFIGURE_FLAG_ENCODE);
            input=avc.createInputSurface();avc.start();
            mgr.openCamera(back,new CameraDevice.StateCallback(){
                public void onOpened(CameraDevice c){
                    if(done){c.close();return;}
                    camera=c;
                    try{
                        CaptureRequest.Builder request=c.createCaptureRequest(CameraDevice.TEMPLATE_RECORD);
                        request.addTarget(input);
                        c.createCaptureSession(Collections.singletonList(input),new CameraCaptureSession.StateCallback(){
                            public void onConfigured(CameraCaptureSession s){
                                if(done){s.close();return;}
                                try{s.setRepeatingRequest(request.build(),null,worker);}catch(Exception e){fail(e.toString());}
                            }
                            public void onConfigureFailed(CameraCaptureSession s){fail("无法配置 720p");}
                        },worker);
                    }catch(Exception e){fail(e.toString());}
                }
                public void onDisconnected(CameraDevice c){c.close();fail("摄像头断开");}
                public void onError(CameraDevice c,int e){c.close();fail("相机错误 "+e);}
            },worker);
            worker.post(new Runnable(){public void run(){
                if(done)return;
                if(SystemClock.elapsedRealtime()-lastFrame>15000){fail("15 秒未收到画面，请重新启动");return;}
                status=summary()+(relay.online?" · 已连接遥控端":" · 等待连接");
                worker.postDelayed(this,1000);
            }});
        }catch(SecurityException e){fail("无法访问后摄，请检查相机权限");}
        catch(Exception e){fail(e.toString());}
    }
    private final MediaCodec.Callback encoded=new MediaCodec.Callback(){
        public void onError(MediaCodec c,MediaCodec.CodecException e){fail(e.toString());}
        public void onInputBufferAvailable(MediaCodec c,int index){}
        public void onOutputFormatChanged(MediaCodec c,MediaFormat f){
            format=f;ByteArrayOutputStream bytes=new ByteArrayOutputStream();
            for(String key:new String[]{"csd-0","csd-1"}){
                ByteBuffer part=f.getByteBuffer(key);if(part==null)continue;
                ByteBuffer dup=part.duplicate();while(dup.hasRemaining())bytes.write(dup.get());
            }
            relay.config=bytes.toByteArray();
        }
        public void onOutputBufferAvailable(MediaCodec c,int index,MediaCodec.BufferInfo info){
            if(done)return;
            try{
                if(info.size==0||(info.flags&MediaCodec.BUFFER_FLAG_CODEC_CONFIG)!=0)return;
                lastFrame=SystemClock.elapsedRealtime();
                ByteBuffer data=c.getOutputBuffer(index);
                if(relay.online){
                    byte[] packet=new byte[5+info.size];
                    ByteBuffer.wrap(packet).put((byte)((info.flags&MediaCodec.BUFFER_FLAG_KEY_FRAME)!=0?Wire.KEY:Wire.FRAME))
                        .putInt(info.size).put(data.duplicate());
                    relay.frame(packet);
                }
                try{files.write(format,requested,data,info);}
                catch(Exception e){
                    requested=false;try{files.finish();}catch(Exception ignored){}
                    files.state="录像失败";relay.error="存储异常，请检查";
                }
            }catch(Exception e){fail(e.toString());}
            finally{c.releaseOutputBuffer(index,false);}
        }
    };
    public void onDestroy(){
        done=true;
        if(relay!=null)relay.stop();
        if(worker!=null)worker.post(()->{
            if(camera!=null)camera.close();
            if(avc!=null)avc.release();
            if(input!=null)input.release();
            try{files.finish();}catch(Exception e){failure="录像封装失败";}
            if(wake.isHeld())wake.release();
            status=failure.isEmpty()?"监控已停止":failure;
            thread.quitSafely();
        });
        super.onDestroy();
    }
}
