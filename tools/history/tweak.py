s=open('orig.cpp').read().replace(' vector<Job>jobs;', '''
 // Reserve both sides of the fine pitch escape paths.
 for(auto &[n,v]:groups)for(auto &a:v)if(a.r[0]=='U'&&a.r[1]<='4'&&names[n].find("unconnected")==string::npos){
    int cx=(a.r[1]%2?48:116)*S,cy=(a.r[1]<='2'?33:99)*S;
    int dx=x(a.p)-cx,dy=y(a.p)-cy;
    int d=abs(dx)>abs(dy)?(dx>0?1:-1):(dy>0?W:-W);
    int index=(abs(d)==1?dy:dx)+30;
    int len=(index%8==0)?-11:11;
    if(names[n].find("/CH")!=string::npos)len=10;
    if(names[n].find("VCAP")!=string::npos||names[n].find("VREF")!=string::npos)len=11;
    int start=a.p;
    for(int j=0;j<abs(len);j++){
     a.p+=d*(len<0?-1:1);
     block(x(a.p)*.125,y(a.p)*.125,0,0,.08,0,n,false,false);
    }
    emit(start,a.p,n); if(abs(dx)>abs(dy)&&names[n].find("/CH")==string::npos&&names[n]!="/GND"){for(int u=-3;u<=3;u++)for(int w=-3;w<=3;w++)if(hypot(u,w)<3.7)mark(obs[a.p+u+w*W],n);}
 }
 vector<Job>jobs;''').replace('score-=8000','score-=8000').replace('if(t.find("/CH")!=string::npos)score-=8000;', '''if(t.find("/CH")!=string::npos){
 if(a.r[0]=='U'||b.r[0]=='U'){
   if(b.r[0]=='U')swap(a,b);
   int cx=a.r[1]%2?48:116,cy=a.r[1]<='2'?33:99;
   int h=abs(y(a.p)-cy*S)/4;
   int dir=(cx==48?-1:1),vdir=y(b.p)>y(a.p)?W:-W;
   int X=(cx==48?35*S+6*h:129*S-6*h);
   int cur=a.p;
   auto go=[&](int dd,int count){int old=cur;while(count-->0){cur+=dd;block(x(cur)*.125,y(cur)*.125,0,0,.08,0,n,false,false);}emit(old,cur,n);};
   go(dir,abs(x(cur)-X)-2);go(dir+vdir,2);go(vdir,abs(y(cur)-y(b.p))-2);go(dir+vdir,2);go(dir,abs(x(cur)-x(b.p)));
   continue;
 }
 score-=8000;}''').replace('35*S+6*h','35*S+6*h').replace('score-=13000','score-=25000')
open('route.cpp','w').write(s)
s=s.replace("500000","1000000").replace("P a=j.a,b=j.b;","P a=j.a,b=j.b;if(a.th)swap(a,b);").replace("int score=m;",'int score=m;if(t=="/D3V3" && m<1200)score=-21000; if(t.find("CLKSEL")!=string::npos)score=-23000; if(t=="/CS1_N"&&m<1800)score=-18200; if(t=="/CLK1")score=-15500;')
open('route.cpp','w').write(s)
