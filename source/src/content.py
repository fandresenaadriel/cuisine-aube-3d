# -*- coding: utf-8 -*-
"""Contenu du site. Règle du projet : n'affirmer que ce qui est visible ou confirmé par Cuisine Aube."""
TEL='438 630-0841'; TELH='+14386300841'; MAIL='jonathan@cuisineaube.ca'

# ---- les 8 cuisines modélisées dans Blender (chiffres relevés dans les fichiers)
K3=[
 dict(s='arche',w='ARCHE',t='Blanc à cadre et îlot de chêne',st='Classique revisité',n=655,led=9.5,room=(8.6,6.0),isl=(3.92,1.05),isln='Îlot',
  short="Une niche en arche s'éclaire derrière un îlot de chêne de près de quatre mètres, sous les poutres.",
  say="Un îlot de près de quatre mètres. Derrière lui, une arche de bois qui garde la lumière.",
  mats=[('chene_placage','Chêne à fil droit'),('quartz_blanc','Quartz blanc veiné'),('poutre_bois','Poutres de bois'),('carrelage_60x60','Carreaux 60 × 60')],
  rend=[('Vue 3D',9/16),('Vue large',16/9),('Le plan, vu de dessus',18/14),('Vue de face',16/9),('La niche en arche',9/16),("L'îlot en cascade",9/16),('Le coin café',9/16)],
  real=('arche',"Blanc et chêne sous un plafond cathédrale",['arche-1','arche-2']),film=True),
 dict(s='noyer',w='NOYER',t='Noyer et laiton',st='Moderne',n=400,led=20.8,room=(5.2,5.6),isl=(2.38,1.00),isln='Îlot',
  short="Façades de noyer à poignées de laiton, îlot de quartz à retombée et coin café derrière ses portes.",
  say="Du noyer partout, une ligne de laiton, et vingt mètres de lumière cachés dans les meubles.",
  mats=[('noyer_facades','Noyer à fil horizontal'),('noyer_etageres','Noyer des étagères'),('quartz_blanc_veine','Quartz blanc veiné'),('sol_pierre_claire','Pierre claire')],
  rend=[("L'îlot",16/9),('Vue de face',16/9),('Le coin café ouvert',16/9),('Le coin café fermé',16/9),("Le détail de l'îlot",16/9)],
  real=('daniel','Projet Daniel',['daniel-1','daniel-5']),film=False),
 dict(s='onyx',w='ONYX',t='Îlot en onyx rétroéclairé',st='Contemporain',n=219,led=2.5,room=(5.8,6.0),isl=(2.6,1.05),isln='Îlot',
  short="La pierre s'allume de l'intérieur : le plateau et les deux retombées éclairent la pièce à eux seuls.",
  say="Éteinte, c'est une pierre. Allumée, c'est la lampe de la maison.",
  mats=[('quartz_onyx_lumineux','Onyx rétroéclairé'),('chene_ilot_vertical','Lames de chêne'),('poutres_bois_fonce','Poutres foncées'),('credence_marbre_blanc','Marbre blanc')],
  rend=[('De face, onyx allumé',16/9),('De face, onyx éteint',16/9),("L'angle, onyx allumé",16/9),("L'angle, onyx éteint",16/9)],
  real=('olivier','Projet Olivier',['olivier-1']),film=False),
 dict(s='quartz',w='QUARTZ',t='Blanc et quartz noir veiné',st='Contemporain',n=346,led=15.6,room=(5.0,5.0),isl=(1.72,0.96),isln='Îlot',
  short="Armoires blanches sans poignées, quartz noir à grandes veines sur l'îlot, le comptoir et le dosseret.",
  say="Le blanc s'efface. Il reste les veines du quartz, dessinées par la lumière du plancher.",
  mats=[('quartz_noir_veine','Quartz noir veiné'),('carrelage_60x60','Carreaux 60 × 60')],
  rend=[('Vue 3D',9/16),('Vue large',16/9),('Le plan, vu de dessus',1),('Vue de face',16/9),('Le mur de la cuisinière',16/9),("L'évier d'angle",9/16),("L'îlot en cascade",9/16)],
  real=('quartznoir','Blanc et quartz noir veiné',['quartznoir-3','quartznoir-4']),film=True),
 dict(s='foret',w='FORÊT',t='Vert forêt et marbre noir',st='Contemporain',n=172,led=3.9,room=(10.0,7.0),isl=(2.46,0.96),isln='Îlot',
  short="Colonnes vert forêt, hauts grège, métro noir et un îlot arrondi qui se termine en tablettes.",
  say="Un vert presque noir, un îlot sans angle, et la lumière pour en découper les bords.",
  mats=[('marbre_noir_marquina','Marbre noir veiné'),('carreaux_metro_noir_brillant','Carreaux métro noirs'),('quartz_blanc_calacatta','Quartz blanc veiné'),('parquet_chene_vannerie','Parquet en damier')],
  rend=[('Vue de face',16/9)],real=('vert','Vert forêt et marbre noir',['vert-1']),film=False),
 dict(s='ligne',w='LIGNE',t='Noyer en ligne, sans poignées',st='Moderne',n=299,led=16.8,room=(5.2,4.4),isl=(2.32,0.95),isln='Îlot',
  short="Un seul mur, du noyer à fil vertical, un îlot à deux retombées et un coin café qui reste allumé.",
  say="Une seule ligne de meubles. Aucune poignée. La lumière indique où poser la main.",
  mats=[('noyer_placage','Noyer à fil vertical'),('quartz_blanc','Quartz blanc veiné'),('carrelage_60x60','Carreaux 60 × 60')],
  rend=[('Vue 3D',9/16),('Vue large',16/9),('Le plan, vu de dessus',1),('Vue de face',16/9),('Le coin café ouvert',9/16),('Le coin café fermé',9/16),('Les DEL au ras du plancher',9/16)],
  real=None,film=True),
 dict(s='chene',w='CHÊNE',t='Chêne et pierre dorée',st='Moderne',n=307,led=4.7,room=(4.8,4.6),isl=None,isln=None,
  short="Un mur de chêne, un coin café à portes escamotables et une péninsule de pierre qui descend au sol.",
  say="Un mur de chêne qui s'ouvre sur le café. Une pierre dorée qui descend jusqu'au sol.",
  mats=[('chene_placage','Chêne à fil droit'),('pierre_onyx','Pierre dorée'),('parquet_chene','Parquet de chêne'),('carrelage_60x60','Carreaux 60 × 60')],
  rend=[('Vue 3D',9/16),('Vue large',16/9),('Le plan, vu de dessus',1),('Vue de face',16/9),('Le mur du coin café',16/9),('Le coin café ouvert',9/16),('Le coin café fermé',9/16),('Le coin café allumé',9/16)],
  real=('onyxdore','Chêne et pierre dorée',['onyxdore-1','onyxdore-5']),film=True),
 dict(s='clair',w='CLAIR',t='Chêne clair et quartz blanc',st='Transitionnel',n=252,led=3.0,room=(4.8,4.6),isl=None,isln=None,
  short="Hauts blancs, bas en chêne clair, quartz blanc et une péninsule en cascade tournée vers la pièce.",
  say="Du blanc en haut, du bois en bas, et la fenêtre au milieu. Le jour fait le reste.",
  mats=[('chene_placage','Chêne à fil droit'),('quartz_blanc','Quartz blanc veiné'),('parquet_chene','Parquet de chêne'),('carrelage_60x60','Carreaux 60 × 60')],
  rend=[('Vue 3D',9/16),('Vue large',16/9),('Le plan, vu de dessus',1),('Vue de face',16/9),('La retombée et les tiroirs',9/16),('Le robinet devant la fenêtre',9/16)],
  real=('caroline','Projet Caroline',['caroline-2','caroline-3']),film=False),
]
GL={'sol':'Au ras du plancher','cafe':'Coin café','haut':'Sous les armoires','gauche':'Côté gauche','susp':'Suspensions','jour':'Lumière du jour','onyx':"Onyx"}
GLK={('arche','cafe'):'Arche et vitrines',('noyer','susp'):'Suspension et spots',('foret','susp'):'Spots sur rail',('clair','gauche'):'Côté cuisson',('chene','gauche'):'Côté coin café',('onyx','susp'):'Suspension'}

# ---- les cuisines réalisées, en photo
P=[
 dict(id='daniel',h='Projet Daniel',meta=['Moderne'],k3='noyer',d="Armoires en noyer foncé, hauts blancs sans poignées, îlot blanc à retombée et tabourets noirs. DEL au ras du plancher et sous les armoires, suspension linéaire, coin café derrière ses portes escamotables.",
  ph=[('daniel-1',1284,1590,"Îlot blanc à base de noyer, quatre tabourets noirs, suspension linéaire et DEL au plancher allumées","L'îlot et ses quatre tabourets"),('daniel-2',1284,1586,"Vue d'angle de l'îlot, du réfrigérateur dans sa colonne de noyer et des armoires hautes blanches","L'îlot, vu d'angle"),('daniel-3',1276,1600,"Allée de travail entre l'îlot et la cuisinière, DEL qui éclairent le plancher des deux côtés","L'allée, DEL au plancher"),('daniel-4',1600,916,"Vue large depuis la porte-patio : coin café ouvert, îlot, cuisinière et tiroirs en noyer","Vue large, coin café ouvert"),('daniel-5',1066,1600,"Coin café en noyer, portes ouvertes, tablettes éclairées par des DEL verticales, cafetières sur le comptoir","Le coin café"),('daniel-6',900,1600,"Coin café fermé : des portes blanc cassé affleurantes, sans poignées, cachent les tablettes","Les portes fermées"),('daniel-7',900,1600,"Coin café ouvert : tablettes en noyer éclairées, machine à espresso rouge et grille-pain","Les portes ouvertes")]),
 dict(id='caroline',h='Projet Caroline',meta=['Transitionnel','Saint-Jérôme'],k3='clair',d="Armoires hautes blanches sans poignées, bas en chêne clair à longues poignées, comptoir et dosseret en quartz blanc veiné d'or, DEL sous les armoires, étagère ouverte en chêne. Un aménagement pensé pour la famille.",
  ph=[('caroline-1',1280,1600,"Dosseret en quartz blanc veiné d'or sous une DEL, robinet en acier brossé devant la fenêtre, bas en chêne clair","Le dosseret et le robinet"),('caroline-2',1280,1600,"Coin cuisinière : hotte en inox, armoires blanches, DEL continue sous les armoires, grille-pain sur le comptoir","Le coin cuisinière"),('caroline-3',1280,1600,"Armoires hautes blanches et étagère ouverte en chêne avec plante, chat noir décoratif et bougies","L'étagère ouverte en chêne")]),
 dict(id='olivier',h='Projet Olivier',meta=['Contemporain','Saint-Calixte'],k3='onyx',d="Îlot en onyx rétroéclairé qui descend en cascade jusqu'au sol, tiroirs en chêne massif à poignées noires, luminaires suspendus en cage, dans une maison de bois rond.",
  ph=[('olivier-1',904,1600,"Îlot en onyx rétroéclairé, veines dorées qui brillent de l'intérieur, tiroirs en chêne et luminaires en cage suspendus aux poutres","L'îlot en onyx rétroéclairé")]),
 dict(id='onyxdore',h='Chêne et pierre dorée',meta=['Moderne'],k3='chene',d="Bas en chêne sans poignées, hauts blanc cassé, comptoir et dosseret en pierre beige à veines dorées, étagères ouvertes, coin café en niche et cellier à vin encastré sous le comptoir en cascade.",
  ph=[('onyxdore-1',900,1600,"Comptoir en cascade en pierre beige veinée, bas en chêne, cellier à vin vitré, étagères ouvertes en chêne","Le comptoir en cascade et le cellier"),('onyxdore-2',900,1600,"Comptoir et dosseret en pierre beige à veines dorées, micro-ondes encastré sous une DEL, ustensiles en bois","Le dosseret en pierre dorée"),('onyxdore-5',1200,1600,"Coin café dans sa niche en chêne : machine à espresso, tasses sur les tablettes, dosseret en pierre beige","Le coin café dans sa niche"),('onyxdore-3',900,1600,"Coin cuisinière : plaque vitrocéramique, cocotte verte, dosseret en pierre dorée et DEL sous les armoires","Le coin cuisinière"),('onyxdore-4',900,1600,"Main qui ouvre une armoire haute blanche au-dessus d'une DEL encastrée, vase et moulins sur la pierre dorée","La DEL sous les armoires")]),
 dict(id='arche',h='Blanc et chêne sous un plafond cathédrale',meta=['Classique revisité'],k3='arche',d="Armoires blanches à cadre, grand îlot en chêne clair avec comptoir en cascade, hotte habillée de chêne, niche en arche, vitrines éclairées et cellier, sous des poutres de bois.",
  ph=[('arche-1',1200,1600,"Vue large : armoires blanches, îlot en chêne clair à comptoir blanc, poutres de bois et plafond cathédrale","Vue large sous les poutres"),('arche-2',1600,1200,"Le mur buffet : niche en arche, vitrines éclairées, armoires blanches à cadre et îlot en chêne","Le mur buffet et son arche")]),
 dict(id='quartznoir',h='Blanc et quartz noir veiné',meta=['Contemporain'],k3='quartz',d="Armoires blanches sans poignées jusqu'au plafond, comptoir, dosseret et îlot en quartz noir à grandes veines blanches, suspensions bleu-gris au-dessus de l'îlot.",
  ph=[('quartznoir-3',1200,1600,"Vue d'ensemble : îlot noir veiné, suspensions coniques, armoires blanches et porte-fenêtre","Vue d'ensemble"),('quartznoir-1',1200,1600,"Armoires blanches jusqu'au plafond, dosseret et comptoir en quartz noir à veines blanches, cuisinière à induction","Le dosseret et la cuisinière"),('quartznoir-2',1200,1600,"Îlot en quartz noir veiné, colonnes blanches et robinet noir devant le dosseret assorti","L'îlot et son robinet noir"),('quartznoir-4',1200,1600,"Îlot en quartz noir à grandes veines blanches et colonnes blanches, dosseret assorti au fond","L'îlot vu de près")]),
 dict(id='marbre',h='Blanc, graphite et quartz marbré',meta=['Moderne'],k3=None,d="Hauts blancs lustrés, bas et colonne gris graphite, îlot en quartz blanc veiné posé en cascade, dosseret assorti jusqu'au plafond, réfrigérateur en inox à écran intégré.",
  ph=[('marbre-1',1280,1600,"Îlot en quartz blanc veiné posé en cascade, réfrigérateur inox à écran, armoires hautes blanches et bas graphite, fenêtre sur les arbres","L'îlot en cascade"),('marbre-2',1400,788,"Vue basse sur la cuisinière inox, le dosseret marbré, la hotte et le réfrigérateur à écran","Le dosseret marbré")]),
 dict(id='noyerblanc',h='Noyer clair et plancher ardoise',meta=['Moderne'],k3=None,d="Hauts blancs à poignées fines, bas et colonne en noyer clair, comptoir et dosseret en quartz blanc veiné, DEL continue sous les armoires et au ras du plancher, carreaux de céramique ardoise.",
  ph=[('noyerblanc-1',1200,1600,"Armoires hautes blanches, bas en noyer clair, DEL sous les armoires et au ras du plancher, carrelage ardoise, réfrigérateur inox","La DEL au ras du plancher")]),
]
CINE=[('daniel','Daniel',.84,'Moderne',"Noyer foncé, îlot blanc à retombée, DEL au ras du plancher.",'daniel-1'),
 ('caroline','Caroline',.9,'Transitionnel · Saint-Jérôme',"Blanc et chêne clair, quartz veiné d'or, pensée pour la famille.",'caroline-1'),
 ('olivier','Olivier',.9,'Contemporain · Saint-Calixte',"Îlot en onyx rétroéclairé dans une maison de bois rond.",'olivier-1'),
 ('marbre','Marbre',.88,'Moderne',"Hauts blancs, bas graphite, îlot en quartz veiné posé en cascade.",'marbre-1'),
 ('onyxdore','Pierre dorée',.85,'Moderne',"Chêne, pierre beige à veines d'or, cellier encastré.",'onyxdore-1'),
 ('arche','Cathédrale',.84,'Classique revisité',"Armoires blanches à cadre, îlot en chêne, niche en arche sous les poutres.",'arche-1'),
 ('quartznoir','Quartz noir',.88,'Contemporain',"Armoires blanches jusqu'au plafond, quartz noir à grandes veines.",'quartznoir-3'),
 ('noyerblanc','Noyer clair',.84,'Moderne',"Noyer clair, quartz blanc, DEL sous les armoires et au sol.",'noyerblanc-1')]

FAQ=[
 ("Que fait Cuisine Aube ?","Cuisine Aube conçoit et réalise des cuisines haut de gamme dans le Grand Montréal : consultation, design et plan 3D, armoires, comptoirs, éclairage DEL intégré au mobilier et coordination des travaux, avec une seule équipe de la démolition à la finition."),
 ("Où Cuisine Aube réalise-t-elle des cuisines ?","Dans le Grand Montréal. Des projets ont aussi été réalisés à Saint-Jérôme et à Saint-Calixte. Pour savoir si votre secteur est couvert, un appel au 438 630-0841 suffit."),
 ("Comment se déroule un projet ?","En trois étapes. Une consultation gratuite où vous présentez votre espace et vos idées, suivie d'une soumission sans engagement. Puis le design et la planification : plan 3D, matériaux présentés sur place, détails arrêtés avant les travaux. Enfin la réalisation, prise en charge par la même équipe jusqu'à la finition."),
 ("Peut-on voir sa cuisine avant les travaux ?","Oui. Le plan 3D fait partie de l'étape de design : l'aménagement et les matériaux sont arrêtés avant de démolir quoi que ce soit."),
 ("Les cuisines 3D de ce site sont-elles de vraies cuisines ?","Ce sont des modèles construits pièce par pièce dans Blender par l'agence Cherry Tech & Design. Sept des huit s'inspirent d'une cuisine réalisée, que vous retrouvez en photo sur la page du modèle. Ils servent à montrer les volumes, les matières et la lumière ; ce ne sont pas les plans remis aux clients."),
 ("Quels styles et quels matériaux ?","Moderne, contemporain, transitionnel ou classique revisité, selon le projet. Les réalisations présentées ici combinent noyer, chêne, armoires blanches, graphite ou vert foncé, quartz veiné, pierre naturelle et onyx rétroéclairé."),
 ("Les DEL intégrées, c'est quoi ?","Des bandes lumineuses installées dans le mobilier : au ras du plancher, sous les armoires hautes, dans le coin café ou le garde-manger. Sur chaque page de cuisine 3D, vous pouvez les allumer une à une et changer leur température de couleur."),
 ("Combien coûte une cuisine ?","Chaque projet est chiffré après la consultation, selon l'espace, les matériaux et les travaux. La consultation et la soumission sont gratuites et sans engagement : appelez au 438 630-0841 ou écrivez à jonathan@cuisineaube.ca."),
 ("Comment prendre rendez-vous ?","Par téléphone au 438 630-0841, par courriel à jonathan@cuisineaube.ca ou avec le formulaire de cuisineaube.ca. Du lundi au vendredi de 9 h à 17 h, et le samedi sur rendez-vous."),
]
STEPS=[
 ('Consultation gratuite','Vous présentez votre espace et vos idées. Cuisine Aube vous remet une soumission, sans engagement.'),
 ('Design et planification','Votre cuisine se dessine en plan, puis en 3D. Les matériaux vous sont présentés sur place et les détails sont arrêtés avant les travaux.'),
 ('Réalisation','La même équipe prend en charge le chantier, de la démolition à la finition. Un seul interlocuteur du début à la fin.'),
]

EXTRA_ALT={'vert-1':"Îlot arrondi à tablettes vert foncé, comptoir blanc et plancher noir à veines blanches, photographié avant les dernières finitions"}
