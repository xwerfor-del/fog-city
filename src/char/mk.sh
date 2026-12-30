python3 build2.py hero2.glb Crouch_Fwd_Loop,Crouch_Idle_Loop,Death01,Hit_Chest,Hit_Head,Idle_Loop,Jog_Fwd_Loop,Jump_Loop,Punch_Cross,Punch_Jab,Roll,Spell_Simple_Shoot,Sprint_Loop,Walk_Loop,Melee_Hook,Hit_Knockback,LayToIdle,Shield_OneShot,Idle_Shield_Loop,Sword_Regular_A,Sword_Regular_B,Sword_Dash,OverhandThrow,Fixing_Kneeling,Idle_FoldArms_Loop,Spell_Simple_Enter
node pose2.cjs; python3 -c "
from PIL import Image
W=Image.new('RGB',(2048,256),(30,24,40))
for i in range(8):a=Image.open(f'/tmp/c{i}.png').convert('RGBA');W.paste(a,(i*256,0),a)
W.save('/tmp/c.png')"
