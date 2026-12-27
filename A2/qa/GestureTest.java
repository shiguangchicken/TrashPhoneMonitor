package cn.tpm;
class GestureTest {
 public static void main(String[] args){
    Gesture g=new Gesture();g.put('U',0);assert g.next(1)=='.';
    for(int i=0;i<10000;i++){
        long now=i*1000L;
        g.put('S',now);assert g.next(now)=='S';
        g.put('U',now+70);g.put('u',now+140);
        assert g.next(now+141)=='U' && g.next(now+200)=='u';
        assert g.next(now+350)=='.';
        g.put('u',now+420);assert g.next(now+480)=='.';
        g.put('S',now+560);g.put('L',now+630);g.drop();g.put('l',now+700);
        assert g.next(now+720)=='.';
    }
    System.out.println("PASS 10000 start, continue, expire, release, disconnect traces");
 }
}
