package cn.tpm;
import android.content.*;
import android.security.keystore.*;
import java.security.*;
import java.security.spec.ECGenParameterSpec;
import java.util.*;
import javax.net.ssl.*;

final class Identity {
    static final String ALIAS="tpm-local";
    static synchronized KeyStore keys()throws Exception{
        KeyStore store=KeyStore.getInstance("AndroidKeyStore");store.load(null);
        if(!store.containsAlias(ALIAS)){
            KeyPairGenerator gen=KeyPairGenerator.getInstance("EC","AndroidKeyStore");
            gen.initialize(new KeyGenParameterSpec.Builder(ALIAS,KeyProperties.PURPOSE_SIGN|KeyProperties.PURPOSE_VERIFY)
                .setAlgorithmParameterSpec(new ECGenParameterSpec("secp256r1"))
                .setDigests(KeyProperties.DIGEST_SHA256,KeyProperties.DIGEST_SHA384,
                            KeyProperties.DIGEST_SHA512,KeyProperties.DIGEST_NONE).build());
            gen.generateKeyPair();
        }
        return store;
    }
    static synchronized byte[] secret(Context ctx){
        SharedPreferences prefs=ctx.getSharedPreferences("auth",0);
        String s=prefs.getString("secret",null);
        if(s!=null)return Base64.getUrlDecoder().decode(s);
        byte[] bytes=new byte[16];new SecureRandom().nextBytes(bytes);
        prefs.edit().putString("secret",Wire.encode(bytes)).apply();return bytes;
    }
    static String code(Context ctx)throws Exception{
        return Wire.encode(Wire.pin(keys().getCertificate(ALIAS).getPublicKey()))+"."+Wire.encode(secret(ctx));
    }
    static SSLServerSocket listen()throws Exception{
        KeyManagerFactory km=KeyManagerFactory.getInstance(KeyManagerFactory.getDefaultAlgorithm());
        km.init(keys(),null);
        SSLContext tls=SSLContext.getInstance("TLS");
        tls.init(km.getKeyManagers(),null,null);
        return (SSLServerSocket)tls.getServerSocketFactory().createServerSocket(Wire.PORT);
    }
}
