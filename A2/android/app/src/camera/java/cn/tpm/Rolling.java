package cn.tpm;
import android.media.*;
import java.nio.ByteBuffer;
import java.io.*;
import java.util.*;

final class Rolling {
    private final File dir;
    private static final long GIB=1L<<30;
    private MediaMuxer mux;
    private long origin;
    private int track;
    int rotation=90;
    private File pending;
    private Journal journal;
    volatile String state="等待关键帧";
    Rolling(File root){dir=new File(root,"TPM");}
    private void reserve() throws IOException {
        if(!dir.isDirectory()&&!dir.mkdirs())throw new IOException("不能创建录像目录");
        File[] files=dir.listFiles((p,n)->n.matches("clip-[0-9]+\\.(mp4|part|journal)"));
        if(files==null)throw new IOException("录像目录不可读");
        Arrays.sort(files,Comparator.comparing(File::getName));
        long total=0;for(File f:files)total+=f.length();
        for(File f:files){
            if(total<=8*GIB-96*1024*1024 && dir.getUsableSpace()>GIB)break;
            long size=f.length();if(f.delete())total-=size;
        }
        if(dir.getUsableSpace()<=GIB||total>8*GIB)throw new IOException("空间不足");
    }
    int recover(){return Journal.recover(dir);}
    void write(MediaFormat fmt,boolean enabled,ByteBuffer b,MediaCodec.BufferInfo info)throws IOException{
        if(!enabled){finish();state="录像已暂停";return;}
        boolean key=(info.flags&MediaCodec.BUFFER_FLAG_KEY_FRAME)!=0;
        if(key&&(mux==null||info.presentationTimeUs-origin>=60000000L)){
            finish();reserve();origin=info.presentationTimeUs;
            pending=new File(dir,"clip-"+System.currentTimeMillis()+".part");
            if(!pending.createNewFile())throw new IOException("录像文件重名");
            journal=new Journal(new File(pending.getPath().replace(".part",".journal")),fmt,rotation);
            mux=new MediaMuxer(pending.getPath(),MediaMuxer.OutputFormat.MUXER_OUTPUT_MPEG_4);
            mux.setOrientationHint(rotation);
            track=mux.addTrack(fmt);mux.start();state="录像中";
        }
        if(mux!=null){
            MediaCodec.BufferInfo sample=new MediaCodec.BufferInfo();
            sample.set(info.offset,info.size,info.presentationTimeUs-origin,info.flags);
            journal.append(b,sample);
            mux.writeSampleData(track,b,sample);
        }
    }
    void finish()throws IOException {
        if(journal!=null){try{journal.close();}finally{journal=null;}}
        if(mux==null)return;
        MediaMuxer current=mux;mux=null;
        try{current.stop();}finally{current.release();}
        if(!pending.renameTo(new File(dir,pending.getName().replace(".part",".mp4"))))
            throw new IOException("录像未完成");
        new File(pending.getPath().replace(".part",".journal")).delete();
    }
}
