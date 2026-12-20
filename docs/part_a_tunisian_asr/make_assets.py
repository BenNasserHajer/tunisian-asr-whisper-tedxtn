import csv, os
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
os.chdir(os.path.dirname(os.path.abspath(__file__)))
os.makedirs("tables",exist_ok=True); os.makedirs("figures",exist_ok=True)
def w(name, header, rows):
    with open(f"tables/{name}.csv","w",newline="",encoding="utf-8") as f:
        c=csv.writer(f); c.writerow(header); c.writerows(rows)

# ---- metriques principales (valeurs du notebook FINAL)
H=["split","systeme","n_seg","WER_norm","CER","MER","WER_ortho","WER_raw","IC95_segments","IC95_talks","notes"]
M=[
["validation","zero-shot standard",546,96.60,67.11,89.56,"","","","","baseline non protégée (boucles)"],
["validation","zero-shot protégé, arabe (baseline retenue)",546,89.48,60.90,88.72,88.89,89.76,"[88.3, 90.6]","","no_repeat_ngram=4, max_new_tokens=128, langue forcée ar"],
["validation","zero-shot protégé, langue auto",546,89.48,60.90,88.72,"","","","","identique à la variante arabe"],
["validation","whisper-small fine-tuné (greedy)",546,40.18,18.79,38.24,39.91,40.18,"[37.3, 43.9]","",""],
["validation","whisper-small fine-tuné (décodage robuste)",546,37.61,16.73,36.51,37.34,37.62,"[36.0, 39.3]","","beams=4, no_repeat=4 + collapse (choisi sur val)"],
["test","zero-shot protégé, arabe (baseline retenue)",840,91.80,65.71,90.70,91.37,91.97,"[90.8, 92.8]","[86.5, 97.6]",""],
["test","whisper-small fine-tuné (greedy)",840,62.47,35.62,52.13,62.17,62.47,"[56.0, 70.4]","[30.2, 121.2]","21 segments en boucle sur TEDx_Ooreedo_Nizar"],
["test","whisper-small fine-tuné (décodage robuste)",840,47.46,26.96,45.15,47.13,47.46,"[44.8, 50.2]","[30.0, 71.9]","système final"],
["test","whisper-medium (extension, 1000 seg., 125 pas)",840,54.92,30.91,52.55,54.52,"","[52.5, 57.3]","","exploratoire, budget réduit"],
]
# IC medium est un IC segments -> corriger colonne
M[-1][8]="[52.5, 57.3]"; M[-1][9]=""
w("metrics_principales",H,M)

w("decodage_validation",["configuration","WER_val","CER_val","MER_val"],[
["beams=4, no_repeat=4 + collapse (retenue)",37.61,16.73,36.51],
["beams=4, no_repeat=4",37.62,16.74,36.52],
["beams=1, no_repeat=0 + collapse",38.29,17.83,37.11],
["beams=1, no_repeat=4 + collapse",39.74,18.02,38.45],
["beams=1, no_repeat=4",39.76,18.03,38.46],
["beams=1, no_repeat=0 (greedy)",40.18,18.79,38.24]])

w("dataset_stats",["split","talks","segments","heures","dur_moy_s","dur_med_s","mots","mots_par_seg","car_par_seg","mots_par_s","vocab","segments_article","segments_apres_filtre","segments_avec_audio"],[
["train",97,15703,22.67,5.20,3.94,205752,13.10,68.81,2.54,30307,15626,15676,13596],
["validation",5,731,1.13,5.58,4.87,11249,15.39,79.18,2.74,3448,731,731,546],
["test",6,842,1.24,5.32,4.43,11833,14.05,73.66,2.63,3630,842,840,840]])

w("types_segments",["split","FOR_pct","MIXED_pct","TUN_pct","CMI_proxy_moy","CMI_article"],[
["train",5.4,46.4,48.2,11.13,20.66],["validation",2.9,69.9,27.2,16.62,24.37],["test",9.0,65.4,25.5,15.97,33.09]])

w("couverture_audio",["indicateur","valeur"],[
["talks attendus",108],["WAV valides",98],["talks sans audio valide",12],
["segments avec audio (total / après filtre)","14982 / 17247"],
["train avec audio",13596],["validation avec audio",546],["test avec audio",840],["heures train avec audio",19.77]])

w("courbe_apprentissage",["pas","wer_val_300_approx","cer_val_300_approx"],[
[500,51.3,24.2],[1000,43.5,20.4],[1500,42.8,19.9],[2000,40.5,18.5],[2500,40.8,19.5],[3000,40.2,18.8]])

T=[("TEDx_Ooreedo_Nizar",1362,103.3,238.0,114.0,1156,199,198,21),
("La_Reconversion_Vers_La_Passion_Teyssir_Ksouri_TEDxBebDiwen",2127,97.4,66.0,62.0,1004,150,165,0),
("The_invisible_war_of_leadership_Achref_Aouadi_TEDxDjerba",2276,89.0,48.0,46.7,878,99,87,0),
("What_I_can_do_in_Tunisia_Rabii_Ben_Brahim_TEDxDjerba",2237,86.1,34.6,34.5,634,62,76,0),
("Be_the_woman_you_always_wanted_to_be_Sarah_Arbi_TEDxJendoubaVille",1690,81.4,25.7,27.1,368,53,37,0),
("Pink_Banana_Good_News_from_Tunisia_Raya_Ben_Guiza_at_TEDxCarthageWomen",2139,96.1,20.8,21.0,355,51,43,0)]
w("wer_par_talk_test",["talk_test","mots_ref","WER_zero_shot","WER_ft_greedy","WER_ft_robuste","subst_robuste","suppr_robuste","insert_robuste","segments_en_boucle_greedy"],[list(t) for t in T])

w("wer_par_type_segment",["type","WER_zero_shot","WER_ft_greedy","WER_ft_robuste"],[["FOR",102.4,60.5,39.0],["MIXED",92.2,65.3,48.2],["TUN",86.2,49.6,46.8]])
w("ic_bootstrap_test",["systeme","WER_norm","IC95_segments","IC95_talks","largeur_segments","largeur_talks"],[
["zero-shot",91.80,"[90.8, 92.8]","[86.5, 97.6]",1.96,11.14],
["fine-tuné greedy",62.47,"[56.0, 70.4]","[30.2, 121.2]",14.40,90.98],
["fine-tuné robuste",47.46,"[44.8, 50.2]","[30.0, 71.9]",5.34,41.83]])

C=[("lexical_substitution",3875,1837),("script_mismatch",2411,1014),("phonetic_near_miss",519,791),("insertion",144,606),("deletion",3516,592),("foreign_other",48,448),("foreign_spelling",0,170),("hesitation",211,93),("orthographic_variant",25,32),("hesitation_deletion",110,22),("intra_word_cs",2,10)]
w("erreurs_categories",["categorie","zero_shot_n","zero_shot_pct","ft_robuste_n","ft_robuste_pct"],[[c,a,round(100*a/10861,1),b,round(100*b/5615,1)] for c,a,b in C])
w("decomposition_sdi",["systeme","substitutions","suppressions","insertions","total","WER_pct","S_pct","D_pct","I_pct"],[
["zero-shot",7091,3626,144,10861,91.8,59.9,30.6,1.2],["fine-tuné robuste",4395,614,606,5615,47.5,37.1,5.2,5.1]])
w("medium_vs_small",["systeme","train_seg","pas","WER_test","CER_test","IC95"],[
["small zero-shot","-","-",91.80,65.71,"[90.8, 92.8]"],["small fine-tuné greedy",13596,3000,62.47,35.62,"[56.0, 70.4]"],
["small fine-tuné robuste",13596,3000,47.46,26.96,"[44.8, 50.2]"],["medium fine-tuné (robuste)",1000,125,54.92,30.91,"[52.5, 57.3]"]])
w("confusions_frequentes",["categorie","reference","hypothese","n"],[
["script_mismatch","de","نعمل",4],["script_mismatch","les","آنا",3],["script_mismatch","de","شنوا",3],["script_mismatch","le","ال",3],["script_mismatch","l'alpha","اللفار",2],
["orthographic_variant","أ","آ",10],["orthographic_variant","آ","أ",4],["orthographic_variant","وآلا","وإلا",2],
["phonetic_near_miss","متع","متاع",11],["phonetic_near_miss","هذايا","هذيا",7],["phonetic_near_miss","أذيا","هذيا",5],["phonetic_near_miss","ولا","وللا",4],["phonetic_near_miss","موش","مش",4],["phonetic_near_miss","هاذوما","هذوما",4],
["lexical_substitution","لي","اللي",19],["lexical_substitution","اللي","لي",16],["lexical_substitution","كل","الكل",6],["lexical_substitution","تو","توا",5]])

# ---------------- figures
plt.rcParams.update({"font.size":10,"axes.spines.top":False,"axes.spines.right":False,"figure.dpi":130})
C1,C2,C3,C4="#8a94a6","#d98b4a","#2f6fb0","#6a4c93"
# 1 comparaison WER/CER test
sy=["zero-shot","small FT\ngreedy","small FT\nrobuste","medium FT\n(exploratoire)"]
wer=[91.80,62.47,47.46,54.92]; cer=[65.71,35.62,26.96,30.91]
x=np.arange(4); fig,ax=plt.subplots(figsize=(7.5,4))
b1=ax.bar(x-0.19,wer,0.38,label="WER norm.",color=C3); b2=ax.bar(x+0.19,cer,0.38,label="CER",color=C2)
for b in list(b1)+list(b2): ax.text(b.get_x()+b.get_width()/2,b.get_height()+1,f"{b.get_height():.1f}",ha="center",fontsize=8)
ax.set_xticks(x,sy); ax.set_ylabel("Erreur (%) — plus bas = meilleur"); ax.set_title("Test TEDxTN (840 segments) : WER et CER"); ax.legend(frameon=False); ax.set_ylim(0,105)
plt.tight_layout(); plt.savefig("figures/comparaison_wer_cer.png"); plt.close()
# 2 decomposition
fig,ax=plt.subplots(figsize=(6.5,3.6)); labs=["zero-shot","small FT robuste"]
S=[59.9,37.1]; D=[30.6,5.2]; I=[1.2,5.1]; y=np.arange(2)
ax.barh(y,S,color=C3,label="Substitutions"); ax.barh(y,D,left=S,color=C2,label="Suppressions"); ax.barh(y,I,left=np.add(S,D),color=C4,label="Insertions")
for i in range(2):
    ax.text(S[i]/2,i,f"{S[i]:.1f}",ha="center",va="center",color="white",fontsize=9)
    ax.text(S[i]+D[i]/2,i,f"{D[i]:.1f}",ha="center",va="center",color="white" if D[i]>4 else "black",fontsize=9)
    ax.text(S[i]+D[i]+I[i]+1,i,f"WER {S[i]+D[i]+I[i]:.1f}",va="center",fontsize=9)
ax.set_yticks(y,labs); ax.set_xlabel("Contribution au WER (points, test)"); ax.set_title("Décomposition S / D / I (test)"); ax.legend(frameon=False,loc="lower right",fontsize=8); ax.set_xlim(0,105); ax.invert_yaxis()
plt.tight_layout(); plt.savefig("figures/decomposition_erreurs.png"); plt.close()
# 3 categories erreurs
cats=[c for c,_,_ in C]; zs=[100*a/10861 for _,a,_ in C]; ft=[100*b/5615 for _,_,b in C]
fig,ax=plt.subplots(figsize=(8,4.6)); yy=np.arange(len(cats))
ax.barh(yy-0.19,zs,0.38,color=C1,label="zero-shot (10 861 erreurs)"); ax.barh(yy+0.19,ft,0.38,color=C3,label="small FT robuste (5 615 erreurs)")
ax.set_yticks(yy,cats); ax.invert_yaxis(); ax.set_xlabel("Part des erreurs (%)"); ax.set_title("Catégories d'erreurs (test)"); ax.legend(frameon=False,fontsize=8)
plt.tight_layout(); plt.savefig("figures/categories_erreurs.png"); plt.close()
# 4 par talk
names=["Ooreedo_Nizar","Reconversion_Ksouri","Invisible_war_Aouadi","Tunisia_Ben_Brahim","Be_the_woman_Arbi","Pink_Banana_Ben_Guiza"]
fig,ax=plt.subplots(figsize=(8.5,4.5)); yy=np.arange(6)
ax.barh(yy-0.26,[t[2] for t in T],0.26,color=C1,label="zero-shot"); ax.barh(yy,[t[3] for t in T],0.26,color=C2,label="FT greedy"); ax.barh(yy+0.26,[t[4] for t in T],0.26,color=C3,label="FT robuste")
for i,t in enumerate(T): ax.text(t[4]+3,i+0.26,f"{t[4]:.1f}",va="center",fontsize=8,color=C3)
ax.set_yticks(yy,names); ax.invert_yaxis(); ax.set_xlabel("WER norm. (%)"); ax.set_title("WER par talk (test)"); ax.legend(frameon=False,fontsize=8,loc="lower right"); ax.axvline(100,color="#999",lw=0.8,ls=":")
plt.tight_layout(); plt.savefig("figures/wer_par_talk_test.png"); plt.close()
# 5 par type
fig,ax=plt.subplots(figsize=(6.5,4)); tt=["FOR","MIXED","TUN"]; x=np.arange(3)
for k,(vals,c,l) in enumerate([([102.4,92.2,86.2],C1,"zero-shot"),([60.5,65.3,49.6],C2,"FT greedy"),([39.0,48.2,46.8],C3,"FT robuste")]):
    bs=ax.bar(x+(k-1)*0.26,vals,0.26,color=c,label=l)
    for b in bs: ax.text(b.get_x()+b.get_width()/2,b.get_height()+1,f"{b.get_height():.0f}",ha="center",fontsize=8)
ax.set_xticks(x,["FOR (latin)","MIXED","TUN (arabe)"]); ax.set_ylabel("WER norm. (%)"); ax.set_title("WER par type de segment (test)"); ax.legend(frameon=False,fontsize=8); ax.set_ylim(0,115)
plt.tight_layout(); plt.savefig("figures/wer_par_type_segment.png"); plt.close()
# 6 IC talks
fig,ax=plt.subplots(figsize=(7.5,3.6))
sysn=["zero-shot","FT greedy","FT robuste"]; m=[91.80,62.47,47.46]
ics=[(90.8,92.8),(56.0,70.4),(44.8,50.2)]; ict=[(86.5,97.6),(30.2,121.2),(30.0,71.9)]
yy=np.arange(3)
for i in range(3):
    ax.errorbar(m[i],i-0.1,xerr=[[m[i]-ics[i][0]],[ics[i][1]-m[i]]],fmt="o",color=C3,capsize=3,label="IC95 segments" if i==0 else None)
    ax.errorbar(m[i],i+0.1,xerr=[[m[i]-ict[i][0]],[ict[i][1]-m[i]]],fmt="s",color=C2,capsize=3,label="IC95 talks" if i==0 else None)
ax.set_yticks(yy,sysn); ax.invert_yaxis(); ax.set_xlabel("WER norm. (%)"); ax.set_title("Incertitude : bootstrap segments vs talks (test)"); ax.legend(frameon=False,fontsize=8)
plt.tight_layout(); plt.savefig("figures/ic_segments_vs_talks.png"); plt.close()
print("ok")
