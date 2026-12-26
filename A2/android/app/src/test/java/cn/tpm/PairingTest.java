package cn.tpm;

import com.google.zxing.BinaryBitmap;
import com.google.zxing.RGBLuminanceSource;
import com.google.zxing.common.BitMatrix;
import com.google.zxing.common.HybridBinarizer;
import com.google.zxing.qrcode.QRCodeReader;
import org.junit.Test;
import static org.junit.Assert.*;

public class PairingTest {
    private static final String KEY = Wire.encode(new byte[16]) + "." + Wire.encode(new byte[16]);
    private static final String PREFIX = "TPM1|" + Wire.PORT + "|";

    @Test public void roundTrip() throws Exception {
        for (String host : new String[]{"192.168.1.9","10.1.2.3","172.31.255.254","100.127.250.254"}) {
            BitMatrix qr = Pairing.qr(host, KEY, 768);
            int[] pixels = new int[768 * 768];
            for (int i = 0; i < pixels.length; i++)
                pixels[i] = qr.get(i % 768, i / 768) ? 0xff000000 : 0xffffffff;
            RGBLuminanceSource src = new RGBLuminanceSource(768, 768, pixels);
            String text = new QRCodeReader().decode(new BinaryBitmap(new HybridBinarizer(src))).getText();
            Pairing pair = Pairing.parse(text);
            assertNotNull(pair);
            assertEquals(host, pair.host);
            assertEquals(KEY, pair.key);
        }
    }
    @Test public void rejectUntrustedHosts() {
        for (String ip : new String[]{"localhost","127.0.0.1","::1","0.0.0.0","8.8.8.8",
                "169.254.1.1","100.63.0.1","100.128.0.1","172.32.0.2","172.15.0.1",
                "192.168.1.256","192.168.01.1","10.1.1.1:80","10.0.1","10.0.0.1."})
            assertNull(Pairing.parse(PREFIX+ip+"|"+KEY));
    }
    @Test public void rejectUnknownOrMalformedCodes() {
        int otherPort = Wire.PORT == 39451 ? 39452 : 39451;
        String data = "10.0.0.1|" + KEY;
        assertNull(Pairing.parse(null));
        assertNull(Pairing.parse("https://example.com"));
        assertNull(Pairing.parse("TPM1|"+otherPort+"|"+data));
        assertNull(Pairing.parse(PREFIX+data+"|more"));
        assertNull(Pairing.parse(PREFIX+data.substring(1,20)));
        assertNull(Pairing.parse(PREFIX+data.replace(".A", "!A")));
        assertNull(Pairing.parse(PREFIX+"10.0.0.1|123456"));
    }
}
