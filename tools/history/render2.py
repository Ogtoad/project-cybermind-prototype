import os
import bpy as b, mathutils as m,csv
b.ops.wm.read_factory_settings(use_empty=True)
sc=b.context.scene; sc.render.engine='CYCLES';sc.cycles.samples=10;sc.cycles.use_denoising=False
sc.render.resolution_x=1080;sc.render.resolution_y=920;sc.render.resolution_percentage=100
sc.world=b.data.worlds.new("Sky");sc.world.use_nodes=True;sc.world.node_tree.nodes["Background"].inputs[0].default_value=(.85,.89,1,1)
sc.render.film_transparent=True
def mat(c):
 a=b.data.materials.new(str(c));a.diffuse_color=(*c,1);return a
slate=mat((.115,.2,.26));base=mat((.24,.36,.4));pcb=mat((.015,.24,.18));ic=mat((.02,.025,.035));tan=mat((.57,.39,.2));gray=mat((.36,.41,.42));silver=mat((.95,.77,.34))
for part,color,z in [('base',base,0),('lid',slate,91)]:
 b.ops.wm.stl_import(filepath=os.getcwd()+'/'+'mechanical/'+part+'.stl')
 ob=b.context.object;ob.location.z=z;ob.data.materials.append(color)
b.ops.mesh.primitive_cube_add(size=1);cube=b.context.object.data;b.context.object.hide_render=True
def box(x,y,z,w,l,h,col):
 o=b.data.objects.new("component",cube.copy());sc.collection.objects.link(o);o.location=(14+x,204-y,z+h/2);o.scale=(w,l,h);o.data.materials.append(col)
z=47;box(82,99,z-1.6,164,198,1.6,pcb)
for r in csv.DictReader(open('placement.csv')):
 x=float(r['PosX']);y=-float(r['PosY']);a=int(float(r['Rot']));n=r['Ref'];d=1 if a==0 else -1
 if n in ['J1','J2','J3','J4','J8','J11']:
  x+=d*1.27;y+=d*11.43
  box(x,y,z,9,33,1.8,ic)
  for s in [-1,1]:
   box(x+4*s,y,z,1,33,9,ic);box(x,y+16*s,z,9,1,9,ic)
   for i in range(10):box(x+1.27*s,y+(i-4.5)*2.54,z,.62,.62,8,silver)
 elif n in ('J5','J7'):box(x,y+29.21,z,2.54,61,8,ic)
 elif n.startswith('J'):box(x,y+6.35,z,2.54,15,7,ic) if n!='J6' else box(x+1.25,y,z,7,6,7,gray)
 elif n in ('U1','U2','U3','U4','U8','U9'):
  box(x,y,z,12,12,.25,gray);box(x,y,z,10,10,1.4,ic)
 elif n.startswith("U"):box(x,y,z,4.4,5,1.4,ic)
 else:
  w,l=(7.3,4.3) if n.startswith('C') and r['Val']=='100uF' else (3.2,2.5) if n=='Y1' or r['Val']=='22uF' else (1.7,.95)
  if abs(a)==90:w,l=l,w
  box(x,y,z,w,l,1,tan if n[0]=='C' else ic)
b.ops.object.light_add(type='AREA',location=(10,-50,390));b.context.object.data.energy=1250000;b.context.object.data.shape='DISK';b.context.object.data.size=240
b.ops.object.camera_add(location=(340,-335,380));cam=b.context.object;cam.rotation_euler=(m.Vector((96,105,43))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=350;cam.data.clip_end=1600;sc.camera=cam;sc.render.filepath=os.getcwd()+'/mechanical/exploded.png';b.ops.render.render(write_still=True)
