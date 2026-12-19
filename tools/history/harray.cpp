#include<bits/stdc++.h>
using namespace std;
const int S=8,W=84*S,H=106*S,L=W*H,M=L*2;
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
 int p=j*W+i;
 if(d<.292)for(int z=0;z<2;z++)if(z==l||hole)mark(obs[p+z*L],n);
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
 P a=j.a,b=j.b;if(a.th&&!b.th)swap(a,b);int n=a.n;bool plane=b.p==-1;
 priority_queue<Q>q;eid++;
 auto add=[&](int p,int par,int g){
 if((epoch[p]==eid&&cost[p]<=g)||(obs[p]&&obs[p]!=n))return;
 epoch[p]=eid;cost[p]=g;pr[p]=par;
 q.push({g+(plane?0:dist(p,b.p)*11/10),p,g});
 };
 add(a.p,-1,0);if(a.th){add(a.p+L,-1,0);}
 int steps=0;
 while(!q.empty()&&steps++<3000000){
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
 if(!plane&&(!via[p%L]||via[p%L]==n))for(int z=0;z<2;z++)if(z!=p/L)add(p%L+z*L,p,g+230);
 }
 return false;
}
int main(){
 string s,r,num;double X,Y,a,b;bool th;
 while(cin>>s>>r>>num>>X>>Y>>a>>b>>th){
 if(!id[s]){id[s]=names.size();names.push_back(s);}
 int n=id[s];block(X,Y,a,b,0,0,n,true,th);
 groups[n].push_back({n,int(round(Y*S)*W+round(X*S)),r,th});
 }
 vector<Job>jobs;
 for(auto [n,v]:groups){
 string t=names[n];
 if(t=="/VCM"){for(auto a:v)if(!a.th)jobs.push_back({a,{0,-1,"",false},-20000});continue;}
 for(int j=1;j<v.size();j++){
 int ii=0,jj=0,m=INT_MAX;
 for(int i=0;i<j;i++)for(int k=j;k<v.size();k++)if(dist(v[i].p,v[k].p)<m){m=dist(v[i].p,v[k].p);ii=i;jj=k;}
 swap(v[j],v[jj]);auto a=v[ii],b=v[j];
 int score=m;if(t=="/REF")score+=20000;
 if(t.find("/CH")!=string::npos)score-=8000;
 if(t.find("/K")!=string::npos)score-=5000;
 if(t.find("VCAP")!=string::npos||t.find("VREF")!=string::npos)score-=13000;
 if(t.find("/CLK")==0)score-=2000;
 jobs.push_back({a,b,score});
 }}
 stable_sort(jobs.begin(),jobs.end(),[](auto a,auto b){return a.score<b.score;});
 int fail=0;
 for(auto j:jobs)if(!run(j)){cerr<<names[j.a.n]<<" "<<j.a.r<<" "<<j.b.r<<"\n";fail++;}
 cerr<<fail<<" failures of "<<jobs.size()<<", "<<nv<<" vias\n";
}
