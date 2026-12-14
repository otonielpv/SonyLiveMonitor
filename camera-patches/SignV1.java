import java.io.*;
import java.security.*;
import java.security.cert.Certificate;
import java.util.*;
import java.util.jar.*;
import java.util.zip.*;
import java.security.cert.X509Certificate;

/**
 * Minimal JAR "v1" signer: SHA1 digests, SHA1withRSA, signature block WITHOUT
 * signed attributes, which is what Android API < 18 accepts (the standard
 * jarsigner output carries signed attributes that break old PackageParser).
 */
public class SignV1 {
  public static void main(String[] a) throws Exception {
    File in = new File(a[0]);
    File out = new File(a[1]);
    String ksFile = a[2], pass = a[3], alias = a[4];
    KeyStore ks = KeyStore.getInstance("JKS");
    try (FileInputStream fis = new FileInputStream(ksFile)) { ks.load(fis, pass.toCharArray()); }
    PrivateKey priv = (PrivateKey) ks.getKey(alias, pass.toCharArray());
    Certificate[] chain = ks.getCertificateChain(alias);

    JarFile jar = new JarFile(in, false);
    Manifest outMan = new Manifest();
    Attributes main = outMan.getMainAttributes();
    main.putValue("Manifest-Version", "1.0");
    main.putValue("Created-By", "SignV1");

    List<String> names = new ArrayList<>();
    for (Enumeration<JarEntry> e = jar.entries(); e.hasMoreElements(); ) {
      JarEntry je = e.nextElement();
      if (je.isDirectory()) continue;
      String n = je.getName();
      if (n.startsWith("META-INF/") && (n.endsWith(".SF") || n.endsWith(".RSA") || n.endsWith(".DSA") || n.equals("META-INF/MANIFEST.MF"))) continue;
      names.add(n);
    }
    Collections.sort(names);
    MessageDigest sha1 = MessageDigest.getInstance("SHA-1");
    for (String n : names) {
      InputStream is = jar.getInputStream(jar.getEntry(n));
      DigestInputStream dis = new DigestInputStream(is, sha1);
      byte[] buf = new byte[8192];
      while (dis.read(buf) != -1) {}
      dis.close();
      Attributes attrs = new Attributes();
      attrs.putValue("SHA1-Digest", Base64.getEncoder().encodeToString(sha1.digest()));
      outMan.getEntries().put(n, attrs);
    }

    Signature sig = Signature.getInstance("SHA1withRSA");
    sig.initSign(priv);

    try (JarOutputStream zos = new JarOutputStream(new FileOutputStream(out))) {
      zos.setLevel(0);
      zos.putNextEntry(new ZipEntry("META-INF/MANIFEST.MF"));
      ByteArrayOutputStream mb = new ByteArrayOutputStream();
      outMan.write(mb);
      byte[] mfBytes = mb.toByteArray();
      zos.write(mfBytes);
      zos.closeEntry();

      Manifest sf = new Manifest();
      Attributes sfMain = sf.getMainAttributes();
      sfMain.putValue("Signature-Version", "1.0");
      sfMain.putValue("Created-By", "1.0 (SignV1)");
      sfMain.putValue("SHA1-Digest-Manifest", Base64.getEncoder().encodeToString(sha1.digest(mfBytes)));
      for (String n : names) {
        Attributes ea = new Attributes();
        ea.putValue("SHA1-Digest", outMan.getAttributes(n).getValue("SHA1-Digest"));
        sf.getEntries().put(n, ea);
      }
      ByteArrayOutputStream sfBuf = new ByteArrayOutputStream();
      sf.write(sfBuf);
      byte[] sfBytes = sfBuf.toByteArray();
      sig.update(sfBytes);
      byte[] signature = sig.sign();

      zos.setLevel(0);
      zos.putNextEntry(new ZipEntry("META-INF/APMODES.SF"));
      zos.write(sfBytes);
      zos.closeEntry();

      zos.setLevel(0);
      zos.putNextEntry(new ZipEntry("META-INF/APMODES.RSA"));
      zos.write(buildPkcs7(chain, signature, sfBytes));
      zos.closeEntry();

      for (String n : names) {
        JarEntry je = jar.getJarEntry(n);
        zos.setLevel(9);
        zos.putNextEntry(new ZipEntry(n));
        InputStream is = jar.getInputStream(je);
        byte[] buf = new byte[8192];
        int r;
        while ((r = is.read(buf)) != -1) zos.write(buf, 0, r);
        is.close();
        zos.closeEntry();
      }
    }
    jar.close();
    System.out.println("signed " + out);
  }

  static byte[] buildPkcs7(Certificate[] chain, byte[] signature, byte[] sfBytes) throws Exception {
    X509Certificate cert = (X509Certificate) chain[0];
    byte[] certEnc = cert.getEncoded();
    byte[] sigAlgOid = derOid("1.2.840.113549.1.1.5");
    byte[] sha1OidReal = derOid("1.3.14.3.2.26");

    byte[] issuer = cert.getIssuerX500Principal().getEncoded();
    byte[] serial = cert.getSerialNumber().toByteArray();
    if (serial.length > 0 && (serial[0] & 0x80) != 0) {
      byte[] t = new byte[serial.length + 1];
      t[0] = 0;
      System.arraycopy(serial, 0, t, 1, serial.length);
      serial = t;
    }
    byte[] issuerAndSerial = derSeq(issuer, derInt(serial));
    byte[] digestAlg = derSeq(sha1OidReal, derNull());
    byte[] encAlg = derSeq(sigAlgOid, derNull());
    byte[] signerInfo = derSeq(derInt(new byte[]{1}), issuerAndSerial, digestAlg, encAlg, derOctet(signature));
    byte[] signerInfos = der((byte)0x31, signerInfo);
    byte[] dataOid = derOid("1.2.840.113549.1.7.1");
    byte[] contentInfo = derSeq(dataOid);
    byte[] certSeq = ctx(0, certEnc);
    byte[] digestAlgs = der((byte)0x31, digestAlg);
    byte[] content = derSeq(derInt(new byte[]{1}), digestAlgs, contentInfo, certSeq, signerInfos);
    byte[] signedDataOid = derOid("1.2.840.113549.1.7.2");
    return derSeq(signedDataOid, ctx(0, content));
  }

  public static byte[] ctx(int tag, byte[] v) { return der((byte) (0xA0 | tag), v); }
  public static byte[] derNull() { return new byte[]{0x05, 0x00}; }
  public static byte[] derOid(String s) {
    String[] p = s.split("\\.");
    ByteArrayOutputStream b = new ByteArrayOutputStream();
    b.write(Integer.parseInt(p[0]) * 40 + Integer.parseInt(p[1]));
    for (int i = 2; i < p.length; i++) {
      long v = Long.parseLong(p[i]);
      if (v == 0) { b.write(0); continue; }
      int len = 0;
      long t = v;
      while (t > 0) { len++; t >>= 7; }
      byte[] tmp = new byte[len];
      for (int j = len - 1; j >= 0; j--) {
        tmp[j] = (byte) ((v & 0x7f) | (j == len - 1 ? 0x00 : 0x80));
        v >>= 7;
      }
      b.write(tmp, 0, len);
    }
    byte[] content = b.toByteArray();
    return der((byte) 0x06, content);
  }
  public static byte[] derInt(byte[] v) { return der((byte) 0x02, v); }
  public static byte[] derOctet(byte[] v) { return der((byte) 0x04, v); }
  public static byte[] derSeq(byte[]... parts) {
    ByteArrayOutputStream b = new ByteArrayOutputStream();
    for (byte[] p : parts) b.write(p, 0, p.length);
    return der((byte) 0x30, b.toByteArray());
  }
  public static byte[] der(byte tag, byte[] content) {
    int len = content.length;
    ByteArrayOutputStream head = new ByteArrayOutputStream();
    head.write(tag);
    if (len < 128) {
      head.write(len);
    } else {
      int n = 0;
      int t = len;
      byte[] tmp = new byte[5];
      while (t > 0) { tmp[n++] = (byte) (t & 0xff); t >>= 8; }
      head.write(0x80 | n);
      for (int i = n - 1; i >= 0; i--) head.write(tmp[i]);
    }
    byte[] h = head.toByteArray();
    byte[] out = new byte[h.length + len];
    System.arraycopy(h, 0, out, 0, h.length);
    System.arraycopy(content, 0, out, h.length, len);
    return out;
  }
}
