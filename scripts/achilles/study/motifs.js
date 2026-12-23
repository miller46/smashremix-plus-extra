// Original shield proposals painted in shield-local coordinates. Negative Y points up.
const ideas=[
 ["Sun and wave","Current design","The gold sun breaks above a single ivory wave. The open space between them keeps both shapes clear at a distance."],
 ["The Dog Star","Iliad · Book 22","Priam sees Achilles racing towards Troy and compares his blazing armour to Orion’s Hound. The long rays stay bright as the inner star turns red."],
 ["Lion of the herd","Iliad · Book 18","Two lions take down a bull on the shield Homer describes. One lion fills the whole disk here, with the flash of a snarl under its eyes."],
 ["The falcon","Iliad · Book 22","Homer compares the pursuit of Hector to a falcon after a dove. The swept feathers echo Achilles’ crest and point into the chase."],
 ["Oceanus","Iliad · Book 18","The river encircles the rim of the original shield. Here the whole ocean curls around a small sun, with ivory foam on the leading edge."],
 ["Peleus’ spear","Iliad · Book 19","A broad ash spearhead with a pair of swept wings. The spear comes from his father. The invented wings stand for his first step."],
 ["The two cities","Iliad · Book 18","One city celebrates a wedding while the other is under siege. A spear divides the ivory gates from the bronze battlements."],
 ["The heavens","Iliad · Book 18","Sun, moon, stars and ocean share one design. The gold circle and silver crescent stay visible after the small stars disappear."],
 ["Sun and meander","The original, reframed","The same sunrise and ivory wave, surrounded by a Greek key. A wide border gives the pattern room when Achilles turns."],
 ["The crested helm","Archaic Greece","A black helmet and a sweeping horsehair crest on terracotta, like a warrior in profile on an Attic vase. The cheek guard and the nose form one sharp opening."],
 ["Horse of Phthia","Black-figure pottery","A warhorse with a short comb of mane. The long cheek, flared nostril and racing eye carry through at small size."],
 ["The Achaean fleet","Iliad · Book 2","A single dark hull carries the whole host to Troy. An ivory sail, gold disk and raised stern give the ship a readable silhouette."],
 ["The Lion Gate","Mycenae","Two lions flank a tapering column, borrowing the arrangement at the gate of Mycenae. The heads are an imagined restoration."],
 ["The winged spear","A Greek key and the spear of Peleus","This combines the wings of the first spear design with a broad meander. The point keeps its ivory edge even at maximum rage."]
];
function artwork(index,rage=0,res=384){
 if(!index)return null;
 const canvas=document.createElement('canvas');canvas.width=canvas.height=res;
 const ctx=canvas.getContext('2d');
 ctx.setTransform(res/240,0,0,res/240,res/2,res/2);
 const gold='#ffca54',ivory='#fff3d1',navy='#192349',blue='#83c7dc',bronze='#da7831';
 const fire='rgb(255,'+Math.round(164-113*rage)+','+Math.round(42+6*rage)+')';
 function path(c,s){ctx.fillStyle=c;ctx.fill(new Path2D(s))}
 function disc(c,x,y,r){ctx.fillStyle=c;ctx.beginPath();ctx.arc(x,y,r,0,Math.PI*2);ctx.fill()}
 function arc(c,r,w){ctx.lineWidth=w;ctx.strokeStyle=c;ctx.beginPath();ctx.arc(0,0,r,0,Math.PI*2);ctx.stroke()}
 function repeat(n,fn){ctx.save();for(let i=0;i<n;i++){fn(i);ctx.rotate(Math.PI*2/n)}ctx.restore()}
 function pair(fn){ctx.save();fn();ctx.scale(-1,1);fn();ctx.restore()}
 function spark(x,y,r,c){ctx.save();ctx.translate(x,y);ctx.scale(r/10,r/10);path(c,'M0 -10 L2.8 -2.8 10 0 2.8 2.8 0 10 -2.8 2.8 -10 0 -2.8 -2.8Z');ctx.restore()}
 function meander(c=gold){
    // Unroll a stepped fret around the outer band.
    const n=15;
    ctx.save();ctx.lineJoin='miter';ctx.lineWidth=4.8;ctx.lineCap='square';ctx.strokeStyle=c;
    repeat(n,()=>{
        const point=(x,y)=>{const a=2*Math.PI/n*x/4,r=111-y*7.1;return [r*Math.sin(a),-r*Math.cos(a)]};
        ctx.beginPath();ctx.moveTo(...point(0,3));
        for(let [x,y] of [[0,0],[3,0],[3,2],[1,2],[1,1],[2,1]])ctx.lineTo(...point(x,y));
        ctx.stroke();ctx.beginPath();ctx.moveTo(...point(1,3));ctx.lineTo(...point(4,3));ctx.stroke();
    });ctx.restore()
 }
 const black='#201a25',clay='#ef924c',ochre='#ffb558';
 switch(index){
 case 1:
    arc(bronze,82,3.5);
    repeat(4,()=>{
        path(gold,'M0 -111 L19 -41 0 -24 -19 -41Z');
        path(ivory,'M0 -111 L0 -24 -19 -41Z');
        path(gold,'M22 -45 L67 -67 45 -22 27 -27Z');
        path(ivory,'M22 -45 L67 -67 27 -27Z');
        disc(ivory,36,-87,4);
        disc(ivory,87,-36,4);
    });
    disc(fire,0,0,29);spark(0,0,24,ivory);break;
 case 2:
    pair(()=>{
        path(gold,'M0 -97 L36 -88 54 -70 86 -75 82 -44 105 -20 83 -23 103 18 78 12 86 51 59 39 56 81 37 69 0 106 0 65 30 33 53 2 41 -42 0 -53Z');
        path(bronze,'M50 -61 L76 -68 64 -38Z M71 4 L75 37 50 20Z M46 40 L41 66 19 75Z');
        path(gold,'M0 -80 L42 -65 65 -37 50 -27 18 -19 0 -8Z');
        path(navy,'M0 -55 L19 -71 13 -47 45 -51 18 -32Z');
        path(ivory,'M53 -21 L36 -4 24 -6 16 -15Z');
        path(fire,'M21 -13 L37 -16 31 -8Z');
        path(gold,'M0 -10 L10 -16 21 3 44 8 56 -10 52 18 32 31 0 21Z');
        path(ivory,'M0 4 L21 6 40 16 32 30 12 30 0 23Z M21 32 L35 31 21 57Z');
        path(gold,'M0 56 L15 51 28 62 0 78Z');
    });
    path(navy,'M-18 8 L18 8 12 17 0 23 -12 17Z');break;
 case 3:
    path(gold,'M-85 -29 Q-60 -76 0 -74 L83 -63 34 -39 103 -31 37 -9 98 10 28 25 65 56 1 52 10 92 -46 55 -40 24 -63 11 -91 38 -103 7 -95 -12Z');
    path(bronze,'M-37 48 Q8 45 60 -3 L22 29 45 44 -10 38 -1 74Z');
    path(navy,'M-88 -29 L-44 -23 43 -50 1 -22 59 -25 0 0 52 3 -6 23 -37 18 -63 -3Z');
    path(ivory,'M-63 -25 L-13 -30 -33 -6 -49 -7Z');
    disc(navy,-42,-19,10);disc(ivory,-45,-22,3.5);
    path(ivory,'M-77 -36 Q-49 -69 16 -60 L-43 -35Z');
    path(ivory,'M-86 -20 L-58 1 Q-84 6 -90 37 Q-116 -3 -86 -20Z');
    path(gold,'M-71 11 L-36 1 -50 34 -76 49 -59 26Z');break;
 case 4:
    disc(gold,4,-10,31);
    path(blue,'M-101 14 C-74 40 -46 34 -6 42 C48 53 75 20 97 -34 C98 57 33 107 -43 79 Q-90 60 -101 14Z');
    path(ivory,'M-105 -4 C-99 -80 -28 -114 41 -81 Q79 -61 83 -19 L68 -29 65 -8 50 -25 Q29 -64 -12 -46 C-65 -26 -40 48 4 51 C-34 53 -77 31 -69 -14 L-77 1 -82 -24Z');
    path(gold,'M-106 20 C-63 66 21 90 74 30 Q37 105 -46 86 Q-86 66 -106 20Z');
    path(navy,'M-34 80 Q21 90 56 63 Q13 103 -34 80Z');
    disc(ivory,77,5,7);disc(ivory,61,16,4.5);disc(ivory,96,-7,4);break;
 case 5:
    pair(()=>{
        path(gold,'M31 -19 L103 -40 Q91 -6 39 0 L29 0Z M32 7 L92 -5 Q80 22 30 27Z M28 34 L71 24 Q57 47 26 54Z');
        path(ivory,'M45 -15 L103 -40 Q92 -20 45 -15Z');
    });
    path(gold,'M0 -110 L29 -44 18 -6 11 1 9 87 0 106 -9 87 -11 1 -18 -6 -29 -44Z');
    path(ivory,'M0 -110 L0 -9 -24 -43Z M-14 20 L14 12 14 22 -14 30Z M-14 42 L14 34 14 44 -14 52Z');
    path(bronze,'M0 -83 L18 -43 0 -8Z');break;
 case 6:
    path(gold,'M0 -103 L17 -55 7 -38 5 74 0 96 -5 74 -7 -38 -17 -55Z');
    path(ivory,'M-97 5 L-69 -15 -40 5 -40 -8 -24 -26 -15 -6 -15 62 -89 47Z');
    path(navy,'M-75 50 V22 A12 12 0 0 1 -51 22 V58Z');
    path(gold,'M15 -7 L28 -7 28 2 39 2 39 -7 50 -7 50 6 63 6 63 -23 74 -23 74 -14 84 -14 84 -23 96 -23 90 47 15 62Z');
    path(navy,'M31 58 V31 A12 12 0 0 1 55 31 V56Z M74 5 H83 V22 H74Z');
    disc(gold,-55,-46,17);path(ivory,'M36 -75 Q26 -47 60 -43 Q42 -25 27 -39 Q11 -58 36 -75Z');
    pair(()=>path(bronze,'M15 71 L72 59 15 87Z'));break;
 case 7:
    arc(gold,102,4);
    path(ivory,'M30 -85 A90 90 0 1 0 85 29 C-10 127 -112 -39 30 -85Z');
    ctx.save();ctx.translate(14,-10);ctx.scale(.84,.84);
    repeat(10,()=>path(gold,'M-9 -35 L0 -59 9 -35Z'));
    disc(gold,0,0,30);disc(fire,0,0,20);
    ctx.restore();
    spark(63,-55,15,ivory);spark(83,-25,8,ivory);spark(32,-77,8,ivory);
    path(blue,'M-74 50 Q-51 54 -32 68 Q4 96 55 68 Q-4 118 -74 50Z');break;
 case 8:
    meander();
    ctx.save();ctx.translate(0,4);
    path(gold,'M-35 3 A35 35 0 0 1 35 3Z');
    for(let i=0;i<7;i++){
        ctx.save();ctx.rotate((i-3)*.447);path(ivory,'M-8 -41 L0 -78 8 -41Z');ctx.restore()
    }
    path(ivory,'M-79 27 C-22 -19 13 61 78 18 C28 84 -14 17 -79 27Z');ctx.restore();break;
 case 9:
    disc(clay,0,0,115);arc(black,106,4);
    path(black,'M-79 -8 Q-78 -80 -6 -93 Q71 -101 96 4 L69 38 Q69 -57 5 -61 Q-37 -64 -55 -14Z');
    path(ochre,'M-65 -35 Q-28 -91 38 -69 Q-19 -98 -65 -35Z');
    path(black,'M-29 -50 L-25 -68 8 -70 8 -45Z M-60 2 Q-58 -54 -7 -52 Q37 -51 48 -9 L50 10 63 32 23 37 7 23 6 64 -46 83 -53 37 -11 14 Q-59 12 -56 25 L-61 43 -74 45Z');
    path(clay,'M-57 -2 Q-22 -8 7 6 L-13 6 -59 3Z M22 4 L36 29 29 27Z M-5 -60 Q42 -63 55 -8 Q46 -47 -5 -51Z');
    path(ivory,'M-54 22 L-21 15 -47 31Z M-45 40 L-3 22 -40 50Z');
    disc(ochre,18,-7,7);disc(black,18,-7,3.5);break;
 case 10:
    disc(black,0,0,115);arc(clay,107,4);
    path(clay,'M-44 -64 L-52 -87 -30 -70 -12 -95 -9 -72 Q29 -83 62 -37 L92 34 72 16 77 57 55 42 59 75 11 42 -2 -22Z');
    path(ochre,'M-47 -56 L-42 -72 -25 -64 Q17 -60 25 -14 L52 75 Q14 107 -44 77 Q-24 37 -18 5 L-57 32 -69 54 -89 49 -95 27 -65 -26 -67 -36Z');
    path(black,'M-17 -60 Q24 -46 38 2 L51 51 33 3 Q11 -42 -17 -60Z M-65 -33 L-27 -42 -44 -23 -57 -23Z M-76 1 L-54 22 -57 28 -81 7Z M-88 38 L-70 34 -81 44Z M-19 1 Q4 -14 -5 -38 Q20 -6 -19 1Z');
    disc(ivory,-49,-32,4.5);disc(black,-82,24,5);
    path(black,'M-32 60 Q13 42 24 21 Q16 51 -38 71Z M-19 77 Q19 62 28 53 Q18 69 -19 77Z');break;
 case 11:
    disc(ochre,0,0,114);arc(black,106,4);
    path(black,'M-98 21 L-77 17 -80 -6 -60 6 Q-26 24 48 12 Q85 3 78 -20 Q74 -28 64 -16 Q72 -43 88 -25 Q104 7 59 39 Q-14 67 -82 30Z');
    path(black,'M-7 -76 H1 V22 H-7Z M-60 -59 L48 -68 53 -61 -60 -53Z');
    path(ivory,'M-45 -50 L-10 -53 -12 6 Q-33 -1 -62 2 Q-46 -22 -45 -50Z M6 -53 L39 -57 Q61 -26 43 4 L6 6Z');
    disc(ivory,-65,19,8);disc(black,-67,18,4);
    path(black,'M-80 47 Q-36 65 5 58 T80 44 Q23 84 -33 70Z M-52 76 Q-5 89 52 72 Q0 107 -52 76Z');
    disc(clay,51,-56,11);
    for(let x=-36;x<46;x+=20)path(ochre,'M'+x+' 21 l-15 20 5 1 17 -22Z');break;
 case 12:
    arc(bronze,108,4);
    path(ivory,'M-28 -79 H28 V-65 H-28Z M-20 -60 H20 L12 -47 9 23 -9 23 -12 -47Z M-19 28 H19 V38 H-19Z M-58 44 H58 V57 H-58Z M-25 63 H25 L19 78 H-19Z');
    pair(()=>{
        path(gold,'M22 -44 L34 -48 36 -55 53 -58 Q63 -66 63 -55 L72 -46 66 -43 78 -33 69 -33 82 -21 73 -22 90 6 87 38 67 38 74 23 65 5 56 38 33 38 45 25 44 -3 19 3 17 -8 38 -20 43 -32 24 -33Z');
        path(gold,'M83 5 Q97 2 90 -27 Q107 9 86 16Z');
        path(bronze,'M55 -48 L65 -34 58 -36 67 -22 56 -26 53 -15 47 -30Z');
        path(bronze,'M63 -22 L75 0 60 5 53 -10Z');
        path(gold,'M33 -3 L25 13 15 13 15 22 32 22 47 -5Z');
        path(navy,'M34 -46 L47 -48 40 -41Z M22 -45 L28 -45 23 -40Z');
    });break;
 case 13:
    meander();
    ctx.save();ctx.scale(.74,.74);
    pair(()=>{
        path(gold,'M31 -19 L103 -40 Q91 -6 39 0 L29 0Z M32 7 L92 -5 Q80 22 30 27Z M28 34 L71 24 Q57 47 26 54Z');
        path(ivory,'M45 -15 L103 -40 Q92 -20 45 -15Z');
    });
    path(gold,'M0 -110 L29 -44 18 -6 11 1 9 87 0 106 -9 87 -11 1 -18 -6 -29 -44Z');
    path(ivory,'M0 -110 L0 -9 -24 -43Z M-14 20 L14 12 14 22 -14 30Z M-14 42 L14 34 14 44 -14 52Z');
    path(fire,'M0 -83 L18 -43 0 -8Z');ctx.restore();break;
 }
 return ctx.getImageData(0,0,res,res)
}
