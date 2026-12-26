package cn.tpm;
import java.io.*;
import java.security.*;
import java.util.*;

final class Wire {
    static final int PORT=39451, CONFIG=1, KEY=2, FRAME=3, STATE=4, ROTATION=5;
    static String encode(byte[] data){return Base64.getUrlEncoder().withoutPadding().encodeToString(data);}
    static byte[] pin(PublicKey key)throws GeneralSecurityException {
        return Arrays.copyOf(MessageDigest.getInstance("SHA-256").digest(key.getEncoded()),16);
    }
    static void send(DataOutputStream out,int type,byte[] data)throws IOException {
        out.writeByte(type);out.writeInt(data.length);out.write(data);out.flush();
    }
    static byte[] read(DataInputStream in)throws IOException{
        int size=in.readInt();
        if(size<1||size>4*1024*1024)throw new IOException("无效数据长度");
        byte[] buf=new byte[size];in.readFully(buf);return buf;
    }
}
