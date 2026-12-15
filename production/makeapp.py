from pathlib import Path
import json,shutil,random,re,html,os
os.chdir(Path(__file__).resolve().parent)
root=Path('../..').resolve()
base=root.parent/'Chapter 5 Tissues'
app=Path('../app')
def read(p):return p.read_text(encoding='utf8')
def write(p,s):p.write_text(s,encoding='utf8')
def dump(v):return json.dumps(v,ensure_ascii=False)
b=json.loads(read(Path('lesson.json')))
slug=b['slug'];title=b['title'];sub=b['sub']
sc=json.loads(read(Path('cache/scenes.json')))
duration=round(sc[-1]['end']+4)
def stamp(t):return f'{int(t)//60:02}:{int(t)%60:02}'
def precise(t):return stamp(t)+f'.{int(t*1000)%1000:03}'
pages=['1-5-homeostasis','4-6-tissue-injury-and-aging','5-1-layers-of-the-skin','5-2-accessory-structures-of-the-skin','5-3-functions-of-the-integumentary-system','5-4-diseases-disorders-and-injuries-of-the-integumentary-system','24-6-energy-and-heat-balance']
sect=['1.5','4.6','5.1','5.2','5.3','5.4','24.6']
idx={'burns-classification':[2,5],'wound_healing':[1,2,5],'thermoregulation_homeostasis':[0,4,6],'skin-glands':[2,3,5],'sebaceous-gland-and-acne':[2,3,5]}[slug]
url='https://openstax.org/books/anatomy-and-physiology-2e/pages/'
links=', '.join(f'<a href="{url+pages[i]}">{sect[i]}</a>' for i in idx)
refs=[
 ('Skin section model','Two cut faces show embedded hairs, coils and deep yellow lobules.','Follow the surface down to a bulb. A follicle can reach deep into the dermis.'),
 ('Epidermal layers','Dark nuclei cluster along a wavy border. Flattened cells form the uppermost layer.','Compare the living basal layer with the keratinized cells at the surface.'),
 ('Skin surface','Fine furrows cross a pale, textured surface.','Surface texture gives limited information about the depth of underlying structures.'),
 ('Hairs at the surface','Short dark shafts project above the skin at an angle.','The visible shaft is made of keratinized cells. Its living source lies deeper.'),
 ('Cutaneous structures','Branches extend below the surface, with slanted hairs, lobules and coiled ducts among them.','Compare a duct reaching the surface with a gland attached to a hair follicle.'),
 ('Thick and thin skin','A hairless region with a thick outer layer sits beside a region with hairs.','Palms and soles have thick skin and eccrine glands but lack hair follicles.'),
 ('Skin histology','The epidermis is on the right. Pink dermis separates it from pale fat at the left.','Locate the sweat coil in connective tissue. The surrounding dermis also contains vessels.'),
 ('Skin tone and texture','Two rows show variations in skin tone, hair and surface texture.','Color alone cannot indicate the depth of an injury or the rate of blood flow.'),
 ('Developing fingernail','The free edge points left. N marks the plate, NB the bed, NF the fold and M the matrix.','The matrix is near the base on the right. Plate material moves left toward the tip. Image © Marius Loots.'),
 ('Nail root and matrix','A fold labeled NF overlaps a thin plate. The matrix lies to the right of the nail bed.','Trace the plate from the root toward the bed. This is a developing nail in longitudinal section. Image © Marius Loots.')]
table={r.split('|')[0]:r.split('|')[1:] for r in read(root/'production/atlas.txt').splitlines()}
atlas=[];desc=[];lines=[title+'  |  '+sub,'BIOL 2401  /  Chapter 6  /  Descriptive transcript','']
for i,(ch,key,pic) in enumerate(zip(sc,b['keys'],b['pics'])):
 name,shape,prompt,job=table[key]
 if key=='sweat' and slug=='skin-glands':name='Eccrine sweat gland'
 atlas.append(dict(id=i+1,name=name,shape=shape,prompt=prompt,job=job,chapter=i,group='3D model',site=ch['title']))
 desc.append(shape+' At right, '+refs[pic][1][0].lower()+refs[pic][1][1:])
 lines.extend([precise(ch['start'])+'  '+ch['title'],'Visual. '+desc[-1]]+[precise(t)+'  '+s for t,_,s in ch['lines']]+[''])
lines+=[precise(sc[-1]['end'])+'  Closing credits','Created by Dr. Victor Garcia Martinez, MSN-FNP, RN','Associate Professor','Lone Star College-North Harris','American English narration by Kokoro af_heart.','','What if…?  |  Audio descriptions and answers']
for (_,q,_idx),ex in zip(b['problems'],b['experiments']):lines+=['',q,ex]
write(app/'transcript.txt','\n'.join(lines));shutil.copy(app/'transcript.txt','../Video/Transcript.txt')
write(app/'descriptions.js','const descriptions='+dump(desc)+';')
for pic in sorted(set(b['pics'])):
 name,shape,job=refs[pic];i=b['pics'].index(pic)
 aid=len(atlas)+1;shutil.copy(f'references/{pic}.jpg',app/f'slides/{aid}.jpg')
 atlas.append(dict(id=aid,name=name,shape=shape,job=job,chapter=i,group='Anatomy reference',site=sc[i]['title']))
quiz=read(root/'production/quiz.txt').split('#'+slug+'\n')[1].split('#')[0].strip().splitlines()
questions=[];rng=random.Random(6)
for row in quiz:
 q,a,*other,why=row.split('|');opts=[a]+other;rng.shuffle(opts)
 assert len(set(opts))==4
 questions.append([q,opts,opts.index(a),why])
assert len(questions)==10
write(app/'atlas.js','const atlas='+dump(atlas)+';\nconst questions='+dump(questions)+';\nconst problems='+dump(b['problems'])+';')
s=read(base/'app/study.js').replace('tissues-keys',slug+'-keys').replace('a slide','a model').replace('Which tissue is shown?', 'Which model is shown?').replace('show ? "Which model is shown?" : t.job','show ? t.prompt : t.job').replace('why: t.name + " · " + t.site + ". " + (show ? t.job : t.shape)','why: t.name + ". " + (show ? t.job : t.shape)')
s=s[:s.index('  // One representative')]+'''  return shuffle(atlas.filter(t=>t.prompt)).slice(0,8).map(t=>specimenCard(t,true));
});
deck($("jobRound"), "Match the function or process", () =>
  shuffle(atlas.filter(t=>t.prompt)).map(t=>specimenCard(t,false)),
);
'''+s[s.index('deck($("testRound"'):]
s=s.replace('atlas.filter((a) => a !== t && a.group !== t.group)','[]').replace(' tissue · Station ',' · View ').replace('<b>Structure</b>','<b>Look for</b>').replace('<b>Location</b>','<b>Video chapter</b>').replace('<b>Function</b>','<b>Connection</b>').replace('Look for the choice that connects the structure with its function.','Use the atlas to compare the choices, then try again.').replace('  next.playbackRate = player.playbackRate;', '  next.defaultPlaybackRate = next.playbackRate = player.playbackRate;')
s=s.replace('  $("casepic").src','  experiment.playbackRate=player.playbackRate;\n  $("casepic").src')
s=s.replace('$("condition").onchange = setCase;', '''$("condition").onchange = setCase;
$("caseReset").onclick=()=>{$("condition").selectedIndex=0; setCase(); $("condition").focus();};''')
write(app/'study.js',s)
s=read(base/'app/index.html').replace('Chapter 5','Chapter 6').replace('Tissues',title).replace('Structure, Location &amp; Function',sub).replace('tissues-a11y',slug+'-a11y').replace('tissues.mp4','lesson.mp4').replace('04:50',stamp(duration)).replace('Small intestine',sc[0]['title']).replace('How do four tissues work together in the small intestine?',html.escape(sc[0]['lines'][0][2])).replace('Identify a slide','Identify a model').replace('Tissue atlas','Interactive atlas').replace('Explore 19 tissue slides',f'Explore {len(atlas)} views').replace('Choose a specimen','Choose a model or reference').replace('Previous slide','Previous view').replace('Next slide','Next view')
s=s.replace('<h2>Predict the outcome</h2>','<div class="row"><h2 class="grow">Predict the outcome</h2><button id="caseReset">Restart</button></div>')
s=s[:s.index('          The models emphasize')]+'''          The left side shows an animated model. The reference on the right shows normal anatomy for comparison. Injury patterns, color, scale and time are simplified. Moving particles illustrate flow, signals or growth as described in each scene. These examples are for anatomy practice and cannot diagnose an injury.</p>
        <p>Choose a chapter to move the player. In Identify, use the unlabeled model to answer eight questions. Match functions and Practice quiz also count first attempts. You can retry, restart or consult the atlas without losing your place. In What if…?, make a prediction before playing the explanation.</p>
      '''+s[s.index('</details>'):]
s=s[:s.index('          Course reading')]+f'          Course reading · OpenStax, <cite>Anatomy and Physiology 2e</cite>, sections {links}.'+s[s.index('</p>',s.index('          Course reading')):]
write(app/'index.html',s.replace('aria-label="English captions"','aria-label="CC · English captions"'))
shutil.copy(base/'app/mark.svg',app)
css=read(base/'app/style.css')+'''
#chapters button {grid-template-columns:auto minmax(0,1fr) auto}
#lab, .rail, #chapters, .bar>* {min-width:0}
#inside button {overflow-wrap:anywhere}
@media(max-width:36rem){.row>*{min-width:0} #chapters button{grid-template-columns:auto minmax(0,1fr) auto}}
html[style*="--lsc-text-scale: 2"] #chapters button{grid-template-columns:minmax(0,1fr)}
html.lsc-high-contrast .answers .miss {color:var(--lsc-ink);border:3px dashed currentColor}
'''
write(app/'style.css',css)
shutil.copy(base/'netlify.toml','../netlify.toml')
write(Path('../.gitignore'),'Video/\nproduction/cache/\n__pycache__/\n.netlify/\n*.onnx\n*.bin\n*.zip\n')
print(title,stamp(duration),len(atlas),'views')
