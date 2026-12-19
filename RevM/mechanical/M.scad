// M open laboratory guard. X right, Y down as viewed from component side.
// Model top uses mirrored Y to match the board. All dimensions mm.
part="assembly";
$fn=48;
W=192; H=210; wall=2.5; floorZ=3; h=32; lidZ=2.5;
module holes(){for(x=[18,174],y=[10,200])translate([x,y,0])children();}
module corners(){for(x=[7,185],y=[7,203])translate([x,y,0])children();}
module slab(w,l,z,r=4){hull()for(x=[r,w-r],y=[r,l-r])translate([x,y,0])cylinder(r=r,h=z);}
module base(){
 difference(){
 union(){
 difference(){slab(W,H,h);translate([wall,wall,floorZ])cube([W-2*wall,H-2*wall,h]);}
 holes()cylinder(d=6,h=11);
 corners()cylinder(d=9.6,h=h);
 }
 holes()translate([0,0,-1])cylinder(d=2.9,h=15);
 corners()translate([0,0,-1])cylinder(d=3.5,h=h+2);
 translate([81,-1,12])cube([38,6,25]);
 for(x=[35:7:63],y=[-1,H-4])for(u=[x,W-x])translate([u,y,15])cube([3,6,11]);
 }
}
module lid(){
 difference(){
 slab(W,H,lidZ);
 corners()translate([0,0,-1])cylinder(d=3.5,h=6);
 for(x=[21,171],y=[39,105,171])translate([x-11,y-24,-1])cube([22,48,6]);
 translate([58,3,-1])cube([82,73,6]);
 translate([82,187,-1])cube([28,19,6]);
 for(x=[55:8:135])translate([x,142,-1])cube([3,24,6]);
 }
}
translate([0,H,0])mirror([0,1,0]){
 if(part=="base"||part=="assembly")base();
 if(part=="lid")lid();
 if(part=="assembly"){
 color("teal")translate([14,6,11])cube([164,198,1.6]);
 color("orange")for(x=[20.73,171.27],y=[39,105,171])translate([x-4.5,y-16.5,12.6])cube([9,33,10]);
 // Assumed 11 mm board-to-board socket gap on both stages.
 color("navy")translate([62.98,6,23.6])cube([72,64,1.6]);
 for(x=[88.38,103.62])color("grey")translate([x-1.27,7.53,12.6])cube([2.54,60.96,11]);
 for(x=[93.46,108.70])color("grey")translate([x-1.27,7.53,25.2])cube([2.54,60.96,11]);
 color("silver")translate([92.19,7.53,36.2])cube([17.78,60.96,1.6]);
 color("gainsboro",.55)translate([0,0,h+24])lid();}
}
