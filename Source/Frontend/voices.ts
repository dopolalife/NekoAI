// Profile: name, pitch ratio, rhythm, brightness, electronic resonance.
export const profiles:[string,number,number,number,boolean][]=[
 ['Ambra',1.09,1.06,.24,false],['Velluto',.88,.89,-.42,false],['Prisma',1.02,1.03,.22,true],['Rame',.91,1.12,-.14,false],['Brina',1.19,.88,.15,false],
 ['Petalo',1.14,1.05,.17,false],['Latte',.96,.84,-.25,false],['Eclisse',.8,.88,-.44,true],['Bolla',1.25,1.1,.12,false],['Neve',.97,.94,.06,false],
 ['Piuma',1.12,1.17,.23,false],['Cometa',1.23,1.11,.34,false],['Cenere',.85,1.06,-.2,false],['Alba',1.07,.93,.12,false],['Bit',1.18,1.15,.42,true],
 ['Perla',1.06,1.01,.04,false],['Miele',.87,.91,-.32,false],['Fiocco',1.21,1.12,.06,false],['Tuono',.81,.92,-.28,false],['Orbita',.96,1.02,-.04,true],
 ['Vento',.93,1.14,.12,false],['Notte',.86,.85,-.35,true],['Rugiada',1.04,.91,.08,false],['Scintilla',1.15,1.19,.33,false],['Cobalto',.91,1.05,.14,true]]
export const greeting=(name:string,en:boolean)=>en?'Hi, I’m '+name+'. Ready to get started?':'Ciao, sono '+name+'! Da dove cominciamo?'
