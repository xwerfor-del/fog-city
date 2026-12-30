import bpy,numpy as np,pickle
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath='/home/claude/anims/humanoid-clips/com.humanoid.clips/Models/UAL2_Standard.fbx')
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
for o in list(bpy.data.objects):
    if o.type=='MESH':bpy.data.objects.remove(o)
MAP={'hips':'pelvis','spine.001':'spine_01','spine.002':'spine_02','spine.003':'spine_03','neck':'neck_01','head':'Head'}
for a,b in(('L','l'),('R','r')):MAP.update({f'shoulder.{a}':f'clavicle_{b}',f'upper_arm.{a}':f'upperarm_{b}',f'forearm.{a}':f'lowerarm_{b}',f'hand.{a}':f'hand_{b}',f'thigh.{a}':f'thigh_{b}',f'shin.{a}':f'calf_{b}',f'foot.{a}':f'foot_{b}',f'toe.{a}':f'ball_{b}'})
C=np.array([[-1,0,0],[0,0,1],[0,1,0.]]);sc=bpy.context.scene
def pose(rest=False):
    o={}
    for k,b in MAP.items():
        m=arm.matrix_world@(arm.data.bones[b].matrix_local if rest else arm.pose.bones[b].matrix);m=np.array(m);R=m[:3,:3]/np.linalg.norm(m[:3,:3],axis=0);o[k]=(C@R@C.T,C@m[:3,3])
    return o
out={'rest':pose(True),'clips':{}}
W=['Melee_Hook','Melee_Hook_Rec','Hit_Knockback','LayToIdle','Shield_OneShot','Idle_Shield_Loop','Sword_Regular_A','Sword_Regular_B','Sword_Regular_C','Sword_Heavy_Combo','Sword_Dash','OverhandThrow','Idle_FoldArms_Loop','Chest_Open','NinjaJump_Start','Idle_Lantern_Loop']
if not arm.animation_data:arm.animation_data_create()
for a in bpy.data.actions:
    n=a.name.split('|')[-1]
    if n not in W:continue
    arm.animation_data.action=a
    if a.slots:arm.animation_data.action_slot=a.slots[0]
    f0,f1=map(int,a.frame_range);fr=[]
    for f in range(f0,f1+1):sc.frame_set(f);fr.append(pose())
    out['clips'][n]=fr;print(n,f1-f0)
pickle.dump(out,open('ual2.pkl','wb'));print({k:v[1].round(2).tolist() for k,v in out['rest'].items()})
