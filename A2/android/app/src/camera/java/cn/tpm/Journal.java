package cn.tpm;
import java.io.*;
import java.nio.ByteBuffer;
import android.media.*;
import java.util.zip.CRC32;

// Rebuild a missing MP4 from the last complete access unit following a process loss.
final class Journal implements Closeable {
    final File path;
    private final FileOutputStream disk;
    private final DataOutputStream out;
    private static final int MAGIC=0x54504d32, MAX=4194304;
    Journal(File root,MediaFormat fmt,int rotation)throws IOException{
        path=root;disk=new FileOutputStream(path);
        out=new DataOutputStream(new BufferedOutputStream(disk,65536));
        try{
            out.writeInt(MAGIC);out.writeInt(rotation);
            for(String k:new String[]{"csd-0","csd-1"}){
                ByteBuffer b=fmt.getByteBuffer(k);
                block(b==null?ByteBuffer.allocate(0):b.duplicate());
            }
        }catch(IOException e){close();throw e;}
    }
    private void block(ByteBuffer b)throws IOException{
        if(b.remaining()>MAX)throw new IOException("帧过大");
        byte[] data=new byte[b.remaining()];b.get(data);
        CRC32 crc=new CRC32();crc.update(data);
        out.writeInt(data.length);out.writeInt((int)crc.getValue());out.write(data);
    }
    void append(ByteBuffer b,MediaCodec.BufferInfo s)throws IOException{
        out.writeLong(s.presentationTimeUs);out.writeInt(s.flags);
        ByteBuffer slice=b.duplicate();slice.position(s.offset);slice.limit(s.offset+s.size);
        block(slice);
        if((s.flags&MediaCodec.BUFFER_FLAG_KEY_FRAME)!=0){out.flush();disk.getFD().sync();}
    }
    public void close()throws IOException{out.close();}
    static byte[] block(DataInputStream in)throws IOException{
        int len=in.readInt(),check=in.readInt();
        if(len<0||len>MAX)throw new IOException("日志长度错误");
        byte[] data=new byte[len];in.readFully(data);
        CRC32 crc=new CRC32();crc.update(data);
        if((int)crc.getValue()!=check)throw new IOException("日志损坏");
        return data;
    }
    static int recover(File dir){
        File[] files=dir.listFiles((f,n)->n.matches("clip-[0-9]+[.]journal"));
        if(files==null)return 0;
        int failed=0;
        for(File file:files){
            String base=file.getPath().replace(".journal","");
            File mp4=new File(base+".mp4"),tmp=new File(base+".part");
            if(mp4.exists()){file.delete();continue;}
            try(DataInputStream in=new DataInputStream(new BufferedInputStream(new FileInputStream(file)))){
                if(in.readInt()!=MAGIC||dir.getUsableSpace()<file.length()+16777216)throw new IOException();
                int rotation=in.readInt();
                MediaFormat fmt=MediaFormat.createVideoFormat("video/avc",1280,720);
                for(String k:new String[]{"csd-0","csd-1"}){
                    byte[] b=block(in);if(b.length>0)fmt.setByteBuffer(k,ByteBuffer.wrap(b));
                }
                MediaMuxer m=new MediaMuxer(tmp.getPath(),MediaMuxer.OutputFormat.MUXER_OUTPUT_MPEG_4);
                try{
                    m.setOrientationHint(rotation);int tr=m.addTrack(fmt);m.start();long last=-1;
                    MediaCodec.BufferInfo info=new MediaCodec.BufferInfo();
                    while(true){
                        long pts;int flags;byte[] data;
                        try{pts=in.readLong();flags=in.readInt();data=block(in);}
                        catch(EOFException end){break;}
                        if(pts<=last||(last<0&&(flags&MediaCodec.BUFFER_FLAG_KEY_FRAME)==0))throw new IOException();
                        info.set(0,data.length,pts,flags);
                        m.writeSampleData(tr,ByteBuffer.wrap(data),info);last=pts;
                    }
                    if(last<=0)throw new IOException();
                    m.stop();
                }finally{m.release();}
                if(!tmp.renameTo(mp4))throw new IOException();
                file.delete();
            }catch(Exception e){failed++;}
        }
        return failed;
    }
}
