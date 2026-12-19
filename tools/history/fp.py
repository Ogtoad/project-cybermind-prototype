s=open('pcb.py').read().replace('RevE','RevF').replace('revE','revF').replace('REV E','REV F').replace("open('../pads'","open('../padsF'").replace("open('../routes'","open('../routesF'").replace("x,y,X,Y=map(float,v)","x,y,X,Y,w=map(float,v)").replace("t.SetWidth(mm(.16))","t.SetWidth(mm(w))")
s=s.replace('k.SaveBoard',"""for i,(x,y) in enumerate([(4,4),(160,4),(4,128),(160,128)],1):
 f=k.FootprintLoad('/usr/share/kicad/footprints/MountingHole.pretty','MountingHole_2.7mm_M2.5')
 f.SetFPID(k.LIB_ID('MountingHole','MountingHole_2.7mm_M2.5'))
 f.SetReference('H'+str(i));f.Reference().SetVisible(False);f.Value().SetVisible(False)
 f.SetAttributes(k.FP_BOARD_ONLY | k.FP_EXCLUDE_FROM_BOM | k.FP_EXCLUDE_FROM_POS_FILES)
 f.SetPosition(pt(x,y));b.Add(f)
k.SaveBoard""")
open('boardF.py','w').write(s)
