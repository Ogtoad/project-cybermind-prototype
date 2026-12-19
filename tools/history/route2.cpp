#include<bits/stdc++.h>
using namespace std;
const int S=8,W=164*S,H=198*S,L=W*H,M=L*3;
int obs[M],via[L],pr[M],cost[M],epoch[M],eid;
struct P{int n,p;string r;bool th;};
vector<string> names(1);
map<string,int> id;
map<int,vector<P>> groups;
int x(int p){return p%W;}int y(int p){return p%L/W;}
void mark(int& v,int n){if(!v)v=n;else if(v!=n)v=-1;}
void block(double X,double Y,double a,double b,double r,int l,int n,bool pad,bool hole){
 int D=ceil(S*(max(a,b)+r+.8));
 for(int j=round(Y*S)-D;j<=round(Y*S)+D;j++)for(int i=round(X*S)-D;i<=round(X*S)+D;i++){
 double d=hypot(max(0.,abs(i*1./S-X)-a),max(0.,abs(j*1./S-Y)-b))-r;
 if(i<0||j<0||i>=W||j>=H)continue;int p=j*W+i;
 if(d<.292)for(int z=0;z<3;z++)if(z==l||hole)mark(obs[p+z*L],n);
 if(d<.49)mark(via[p],(pad||hole)?-1:n);
 }
}
int dist(int p,int q){int a=abs(x(p)-x(q)),b=abs(y(p)-y(q));return 10*max(a,b)+4*min(a,b);}
struct Job{P a,b;int score;};
struct Q{int f,p,g;bool operator<(const Q&t)const{return f>t.f||(f==t.f&&g<t.g);}};
int nv=0;
void emit(int p,int q,int n){
 if(p==q)return;
 bool v=p/L!=q/L;
 cout<<names[n]<<" "<<(v?"v":to_string(p/L))<<" "<<x(p)*.125<<" "<<y(p)*.125<<" "<<x(q)*.125<<" "<<y(q)*.125<<"\n";
 if(v){nv++;block(x(p)*.125,y(p)*.125,0,0,.275,0,n,false,true);}
}
bool run(Job j){
 P a=j.a,b=j.b;if(a.th)swap(a,b);int n=a.n;bool plane=b.p==-1;
 priority_queue<Q>q;eid++;
 auto add=[&](int p,int par,int g){
 if((epoch[p]==eid&&cost[p]<=g)||(obs[p]&&obs[p]!=n))return;
 epoch[p]=eid;cost[p]=g;pr[p]=par;
 q.push({g+(plane?0:dist(p,b.p)*15/10),p,g});
 };
 add(a.p,-1,0);if(a.th){add(a.p+L,-1,0);add(a.p+2*L,-1,0);}
 int steps=0;
 while(!q.empty()&&steps++<300000){
 auto [f,p,g]=q.top();q.pop();if(g!=cost[p])continue;
 if(plane?!via[p%L]:(p==b.p||(b.th&&p%L==b.p))){
 if(plane)emit(p,p+L,n);
 int last=p,dir=0;
 while(p!=-1){
 block(x(p)*.125,y(p)*.125,0,0,.08,p/L,n,false,false);
 int z=pr[p];
 if(z<0||z-p!=dir){emit(last,p,n);last=p;dir=z-p;}
 p=z;
 }
 return true;
 }
 for(int d:{1,-1,W,-W,W-1,W+1,-W+1,-W-1}){
 int u=p+d;if(x(u)<10||x(u)>W-10||y(u)<10||y(u)>H-10)continue;
 add(u,p,g+((abs(d)==1||abs(d)==W)?10:14)+(pr[p]>=0&&p-pr[p]!=d?14:0)+(p>=L));
 }
 if(!plane&&(!via[p%L]||via[p%L]==n))for(int z=0;z<3;z++)if(z!=p/L)add(p%L+z*L,p,g+230);
 }
 return false;
}
int main(int argc,char** argv){int seed=atoi(argv[1]);mt19937 rnd(seed);
 string s,r,num;double X,Y,a,b;bool th;
 while(cin>>s>>r>>num>>X>>Y>>a>>b>>th){
 if(!id[s]){id[s]=names.size();names.push_back(s);}
 int n=id[s];block(X,Y,a,b,0,0,n,true,th);
 groups[n].push_back({n,int(round(Y*S)*W+round(X*S)),r,th});
 }

 for(int i:{4,160})for(int j:{4,194})block(i,j,0,0,2.7,0,-1,true,true);
 // Reserve both sides of the fine pitch escape paths.
 for(auto &[n,v]:groups)for(auto &a:v)if(a.r.size()==2&&a.r[0]=='U'&&(a.r[1]<='4'||a.r[1]>='8')&&names[n].find("unconnected")==string::npos){
    int cx=(x(a.p)<82*S?48:116)*S,cy=(33+66*(y(a.p)/(66*S)))*S;
    int dx=x(a.p)-cx,dy=y(a.p)-cy;
    int d=abs(dx)>abs(dy)?(dx>0?1:-1):(dy>0?W:-W);
    int index=(abs(d)==1?dy:dx)+30;
    int len=(index%8==0)?-11:11;
    if(names[n].find("/CH")!=string::npos)len=10;
    if(names[n].find("VCAP")!=string::npos||names[n].find("VREF")!=string::npos)len=11;
    if(cx==116*S&&abs(d)==W&&dy>0)len=-len;
    bool dig=abs(dx)>abs(dy)&&dx*(cx==48*S?1:-1)>0; if(dig)len=len<0?-12:12;
    int start=a.p;
    for(int j=0;j<abs(len);j++){
     a.p+=d*(len<0?-1:1);
     block(x(a.p)*.125,y(a.p)*.125,0,0,.08,0,n,false,false);
    }
    emit(start,a.p,n); if(dig){emit(a.p,a.p+L,n);a.th=true;}
 }
 for(auto &[n,g]:groups)for(auto &a:g)if((a.r=="U7"||a.r=="U10")&&names[n].find("unconnected")==string::npos){int d=x(a.p)<83*S?-1:1; int start=a.p; if((int(round((y(a.p)/(double)S-(a.r=="U7"?94:106))/.65))+3+seed%2)%2)d=-d;for(int z=0;z<11;z++){a.p+=d;block(x(a.p)*.125,y(a.p)*.125,0,0,.08,0,n,false,false);}emit(start,a.p,n);emit(a.p,a.p+L,n);a.th=true;}
 vector<Job>jobs;
 for(auto [n,v]:groups){
 string t=names[n];
 if(t=="/GND"||t=="/A5V"){for(auto a:v)if(!a.th)jobs.push_back({a,{0,-1,"",false},-20000});continue;}
 for(int j=1;j<v.size();j++){
 int ii=0,jj=0,m=INT_MAX;
 for(int i=0;i<j;i++)for(int k=j;k<v.size();k++)if(dist(v[i].p,v[k].p)<m){m=dist(v[i].p,v[k].p);ii=i;jj=k;}
 swap(v[j],v[jj]);auto a=v[ii],b=v[j];
 int score=m;if(t=="/D3V3" && m<1200)score=-21000; if(t.find("CLKSEL")!=string::npos)score=-19000; if(t=="/CS1_N"&&m<1800)score=-18200;
 if(t=="/CLK1")score-=(seed%10)*420;
 if(score>=0&&t.find("ADC")==string::npos)score-=rnd()%500;
 
 if(t.find("/CH")!=string::npos){
 if(a.r[0]=='U'||b.r[0]=='U'){
   if(b.r[0]=='U')swap(a,b);
   int cx=x(a.p)<82*S?48:116,cy=33+66*(y(a.p)/(66*S));
   int h=abs(y(a.p)-cy*S)/4;
   int dir=(cx==48?-1:1),vdir=y(b.p)>y(a.p)?W:-W;
   int X=(cx==48?35*S+6*h:129*S-6*h);
   int cur=a.p;
   auto go=[&](int dd,int count){int old=cur;while(count-->0){cur+=dd;block(x(cur)*.125,y(cur)*.125,0,0,.08,0,n,false,false);}emit(old,cur,n);};
   go(dir,abs(x(cur)-X)-2);go(dir+vdir,2);go(vdir,abs(y(cur)-y(b.p))-2);go(dir+vdir,2);go(dir,abs(x(cur)-x(b.p)));
   continue;
 }
 score-=8000;}
 if(t.find("/K")!=string::npos)score-=5000;
 if(t.find("VCAP")!=string::npos||t.find("VREF")!=string::npos)score-=25000;
 if(t.find("/CLK")==0)score-=2000;
 if(t=="/RESET_N"&&(a.r=="U1"||b.r=="U1"))score=-13000; if(t.find("GPIO3")!=string::npos)score=-1000; if(t=="/PWDN_N"&&m>3000)score-=seed%4*550;
 if(t=="/OE_N"&&m<1400)score=-21500+rnd()%5000; if(t=="/B4"||t=="/B3"||t=="/B6")score=-21500+rnd()%7000; if(t=="/CLK2"||t=="/CLK1")score=-2500-rnd()%6000;
 jobs.push_back({a,b,score});
 }}
 stable_sort(jobs.begin(),jobs.end(),[](auto a,auto b){return a.score<b.score;});
 int fail=0;
 for(auto j:jobs)if(!run(j)){cerr<<names[j.a.n]<<" "<<j.a.r<<" "<<j.b.r<<"\n";fail++;}
 cerr<<fail<<" failures of "<<jobs.size()<<", "<<nv<<" vias\n";
}
