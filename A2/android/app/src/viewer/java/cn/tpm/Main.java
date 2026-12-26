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
    private static final int SCAN_PERMISSION = 10;
    private PairingScanner scanner;
    private Button scan;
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
        label("云台遥控 A2",26);
        scan=button("扫码配对",v->scan());
        host=new EditText(this);host.setHint("相机端 IP 或 VPN 地址");host.setSingleLine();
        host.setText(getPreferences(0).getString("host",""));root.addView(host);
        code=new EditText(this);code.setHint("扫码自动填入，或粘贴配对密钥");code.setSingleLine();
        code.setInputType(129);code.setSaveEnabled(false);
        code.setImportantForAutofill(View.IMPORTANT_FOR_AUTOFILL_NO);root.addView(code);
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
                if(e.getActionMasked()==MotionEvent.ACTION_DOWN&&active!=null&&active.fresh()&&motion=='S'){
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
    private void scan(){
        if(active!=null)return;
        if(checkSelfPermission(android.Manifest.permission.CAMERA)!=android.content.pm.PackageManager.PERMISSION_GRANTED){
            requestPermissions(new String[]{android.Manifest.permission.CAMERA},SCAN_PERMISSION);
            return;
        }
        getSystemService(InputMethodManager.class).hideSoftInputFromWindow(code.getWindowToken(),0);
        scanner=new PairingScanner(this);
    }
    @Override public void onRequestPermissionsResult(int request,String[] permissions,int[] results){
        super.onRequestPermissionsResult(request,permissions,results);
        if(request!=SCAN_PERMISSION)return;
        if(results.length>0 && results[0]==android.content.pm.PackageManager.PERMISSION_GRANTED)scan();
        else state.setText("扫码需要相机权限，也可手动输入地址和密钥");
    }
    protected void onPause(){
        motion='S';
        if(scanner!=null){scanner.dismiss();scanner=null;}
        super.onPause();
    }
    protected void onStop(){disconnect();super.onStop();}
    void disconnect(){
        scan.setEnabled(true);
        Session s=active;active=null;motion='S';record=0;
        if(s!=null){new Thread(s::close).start();state.setText("已断开");}
        getWindow().clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
    }
    void connect(){
        if(active!=null){disconnect();return;}
        String address=host.getText().toString().trim(),key=code.getText().toString().trim();
        if(address.isEmpty()||!Pairing.validKey(key)){
            state.setText("请填写地址和完整配对密钥");return;
        }
        getSystemService(InputMethodManager.class).hideSoftInputFromWindow(code.getWindowToken(),0);
        getPreferences(0).edit().putString("host",address).apply();
        state.setText("正在验证相机…");getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        scan.setEnabled(false);
        active=new Session(address,key);new Thread(active).start();
    }
    final class Session implements Runnable {
        String address;
        byte[] pin,secret;
        volatile Socket socket;
        volatile long tick,lastState;
        boolean fresh(){return lastState>0 && SystemClock.elapsedRealtime()-lastState<420;}
        Session(String addr,String key){
            address=addr;pin=Base64.getUrlDecoder().decode(key.substring(0,22));
            secret=Base64.getUrlDecoder().decode(key.substring(23));
        }
        void close(){try{if(socket!=null)socket.close();}catch(Exception ignored){}}
        void transmit(DataOutputStream out){
            try{
                char previous='S';boolean blocked=false;
                while(active==this){
                    char key=motion;
                    if(key=='S')blocked=false;else if(!fresh())blocked=true;
                    if(blocked)key='S';
                    char cmd=key==previous?Character.toLowerCase(key):key;
                    if(key=='S')cmd='S';
                    // Never reissue a start after timeouts until the actual finger is lifted.
                    if(!fresh() && motion!='S')previous=motion;
                    else previous=key;
                    if(record!=0 && key=='S' && fresh()){cmd=record;record=0;}
                    out.writeLong(tick);out.writeByte(cmd);out.flush();
                    SystemClock.sleep(70);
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
                if(in.read()!=1){message="配对验证失败，请重新扫码或检查密钥";return;}
                new Thread(()->transmit(out)).start();
                int rotation=90;
                MediaCodec.BufferInfo info=new MediaCodec.BufferInfo();
                while(active==this){
                    int type=in.readUnsignedByte();byte[] bytes=Wire.read(in);
                    if(type==Wire.STATE){
                        String[] parts=new String(bytes,"UTF-8").split(" ",2);tick=Long.parseLong(parts[0]);lastState=SystemClock.elapsedRealtime();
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
                    // On a busy device pending output can hold all of the codec buffers.
                    long deadline=SystemClock.elapsedRealtime()+500;
                    int i;
                    while((i=decoder.dequeueInputBuffer(10000))<0){
                        if(active!=this)return;
                        int j=decoder.dequeueOutputBuffer(info,1000);
                        if(j>=0)decoder.releaseOutputBuffer(j,true);
                        if(SystemClock.elapsedRealtime()>=deadline){message="视频解码超时，请重新连接";return;}
                    }
                    decoder.getInputBuffer(i).put(bytes);
                    decoder.queueInputBuffer(i,0,bytes.length,System.nanoTime()/1000,type==Wire.CONFIG?MediaCodec.BUFFER_FLAG_CODEC_CONFIG:0);
                    while(true){
                        int j=decoder.dequeueOutputBuffer(info,1000);
                        if(j==MediaCodec.INFO_TRY_AGAIN_LATER)break;
                        if(j>=0)decoder.releaseOutputBuffer(j,true);
                    }
                }
            }catch(SSLHandshakeException e){message="无法验证相机身份，请确认设备并重新扫码";}
            catch(ConnectException | NoRouteToHostException | UnknownHostException e){
                message="无法连接相机，请检查监控是否启动和当前网络地址";
            }catch(Exception e){message="连接失败或中断 · "+e.getClass().getSimpleName();}
            finally{
                close();if(decoder!=null)decoder.release();
                String msg=message;ui.post(()->{if(active==this){disconnect();state.setText(msg);}});
            }
        }
    }
}
