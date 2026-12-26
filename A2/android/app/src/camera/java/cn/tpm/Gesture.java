package cn.tpm;
final class Gesture {
    private char cmd;
    private boolean start,neutral;
    private long deadline;
    synchronized void drop(){cmd=0;start=neutral=false;}
    synchronized void put(char c,long now){
        if(cmd!=0&&now>=deadline)drop();
        if(c=='S'){drop();neutral=true;return;}
        if(neutral&&"LRUD".indexOf(c)>=0){
            cmd=c;neutral=false;start=true;
        }else if(cmd==0||c!=Character.toLowerCase(cmd)){drop();return;}
        deadline=now+210;
    }
    synchronized char next(long now){
        if(cmd!=0&&now>=deadline)drop();
        if(cmd==0)return neutral?'S':'.';
        if(start){start=false;return cmd;}
        return Character.toLowerCase(cmd);
    }
}
