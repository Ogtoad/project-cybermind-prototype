s=open('route.cpp').read().replace('score=-23000','score=-19000').replace('int main(){','int main(int argc,char** argv){int seed=atoi(argv[1]);mt19937 rnd(seed);').replace('int start=a.p;', '''if(cx==116*S&&names[n].find("CLKSEL")!=string::npos)len=seed%2?-len:len;
    int start=a.p;''').replace('if(t=="/CS1_N"&&m<1800)score=-18200; if(t=="/CLK1")score=-15500;', '''if(t=="/CS1_N"&&m<1800)score=-18200;
 if(t=="/CLK1")score=-15500;
 if(score>=0&&t.find("ADC")==string::npos)score-=rnd()%9000;
 ''').replace('1000000','600000')
open('var.cpp','w').write(s)
