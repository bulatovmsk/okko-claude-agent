/* DS Unlock — локальный плагин Figma. */
async function resetSelection(action) {
  const detachInstances = action === 'detach-all';
  const stats = { layouts: 0, limits: 0, bindings: 0, detached: 0, layoutsRemaining: 0 };
  const errors = [];
  const variables = new Map(), styles = new Map(), fonts = new Map();
  const textFields = new Set(['fontFamily','fontStyle','fontWeight','fontSize','lineHeight','letterSpacing','paragraphSpacing','paragraphIndent']);
  const composite = new Set(['fills','strokes','effects','layoutGrids','textRangeFills','componentProperties']);
  const dimensions = new Set(['width','height']);
  const limits = ['minWidth','maxWidth','minHeight','maxHeight'];
  const clone = v => v == null ? v : JSON.parse(JSON.stringify(v));
  const equal = (a,b) => JSON.stringify(a) === JSON.stringify(b);
  const children = n => 'children' in n ? Array.from(n.children) : [];
  const isText = n => typeof n.getStyledTextSegments === 'function';
  const isAuto = n => n && 'layoutMode' in n && n.layoutMode !== 'NONE';
  function warn(n, operation, e) { errors.push(`${n.name} (${n.id}): ${operation}: ${String(e)}`); }
  async function attempt(n, op, f) { try { return await f(); } catch(e) { warn(n,op,e); return undefined; } }
  function ancestor(n, predicate) { for(let p=n.parent;p;p=p.parent) if(predicate(p)) return p; return null; }
  function cached(map,key,fn) { if(!map.has(key)) map.set(key,Promise.resolve().then(fn)); return map.get(key); }
  async function style(id) { return typeof id === 'string' && id ? cached(styles,id,()=>figma.getStyleByIdAsync(id)) : null; }
  async function resolved(alias,n) {
    if(!alias || !alias.id) return undefined;
    const v=await cached(variables,alias.id,()=>figma.variables.getVariableByIdAsync(alias.id));
    if(!v) throw Error('Variable unavailable: '+alias.id);
    return v.resolveForConsumer(n).value;
  }
  function hasBindings(obj) { return !!obj && Object.values(obj).some(x=>x && (Array.isArray(x)?x.length>0:typeof x==='object'?Object.keys(x).length>0:true)); }
  function rgba(v) { return v && typeof v.r==='number' && typeof v.g==='number' && typeof v.b==='number'; }
  function rgb(v) { return {r:v.r,g:v.g,b:v.b}; }
  const close=(a,b)=>Math.abs(a-b)<0.001;
  function sameRGB(a,b) {return rgba(a)&&rgba(b)&&close(a.r,b.r)&&close(a.g,b.g)&&close(a.b,b.b);}
  async function bakePaint(p,n,source) {
    let out=clone(p), count=0;
    if(p.type==='SOLID') {
      const bindings={...(source && source.boundVariables),...p.boundVariables};
      for(const [field,alias] of Object.entries(bindings)) {
        const val=await resolved(alias,n);
        out=figma.variables.setBoundVariableForPaint(out,field,null);
        if(field==='color' && rgba(val)) {
          // Preserve the current visible RGB if already resolved; otherwise use active mode.
          const alpha=typeof val.a==='number'?val.a:1;
          const oldOpacity=p.opacity===undefined?1:p.opacity;
          out={...out,color:rgb(val),opacity:sameRGB(p.color,val)&&close(oldOpacity,alpha)?oldOpacity:Math.min(1,oldOpacity*alpha)};
          if(!sameRGB(p.color,val)) delete out.sourceColor;
        } else if(field==='opacity' && typeof val==='number') out={...out,opacity:val};
        count++;
      }
    } else if(Array.isArray(p.gradientStops)) {
      out.gradientStops=[];
      for(let i=0;i<p.gradientStops.length;i++) {
        const stop=p.gradientStops[i], src=source && source.gradientStops && source.gradientStops[i];
        const s=clone(stop), bindings={...(src&&src.boundVariables),...stop.boundVariables};
        for(const [field,alias] of Object.entries(bindings)) {
          const v=await resolved(alias,n);
          if(field==='color' && rgba(v)) {s.color={...rgb(v),a:v.a===undefined?1:v.a}; if(!sameRGB(stop.color,v)) delete s.sourceColor;}
          if(s.boundVariables) delete s.boundVariables[field]; count++;
        }
        if(s.boundVariables&&!Object.keys(s.boundVariables).length) delete s.boundVariables;
        out.gradientStops.push(s);
      }
    }
    return {value:out,count};
  }
  async function bakeArray(n,prop,styleProp,styleValue,helper) {
    if(!Array.isArray(n[prop])) return;
    const linked=await style(n[styleProp]), src=linked && linked[styleValue];
    const result=[]; let count=0;
    for(let i=0;i<n[prop].length;i++) {
      const original=n[prop][i], source=src&&src[i];
      if(helper==='paint') {const p=await bakePaint(original,n,source);result.push(p.value);count+=p.count;continue;}
      let out=clone(original);
      const bindings={...(source&&source.boundVariables),...original.boundVariables};
      for(const [field,alias] of Object.entries(bindings)) {
        const value=await resolved(alias,n);
        out=figma.variables[helper](out,field,null);
        if(field==='offsetX'||field==='offsetY') out={...out,offset:{...out.offset,[field==='offsetX'?'x':'y']:value}};
        else if(field==='color'&&rgba(value)) {out={...out,color:{...rgb(value),a:value.a===undefined?1:value.a}}; if(!sameRGB(original.color,value)) delete out.sourceColor;}
        else if(field in out && (typeof value==='number'||typeof value==='boolean')) out={...out,[field]:value};
        count++;
      }
      result.push(out);
    }
    if(count) {
      const method='set'+styleProp[0].toUpperCase()+styleProp.slice(1)+'Async';
      if(linked && typeof n[method]==='function') await n[method]('');
      n[prop]=result;stats.bindings+=count;
    }
  }
  async function loadTextFonts(n) {
    let names=[];
    if(n.characters.length) names=n.getRangeAllFontNames(0,n.characters.length);
    else if(n.fontName!==figma.mixed) names=[n.fontName];
    await Promise.all(names.map(font=>cached(fonts,JSON.stringify(font),()=>figma.loadFontAsync(font))));
  }
  async function bakeText(n) {
    if(!n.characters.length) return;
    const originalParagraph={paragraphSpacing:n.paragraphSpacing,paragraphIndent:n.paragraphIndent};
    const segments=n.getStyledTextSegments(['boundVariables','fills','fillStyleId','textStyleId','fontName','fontSize','lineHeight','letterSpacing','paragraphSpacing','paragraphIndent']);
    let loaded=false;
    async function ensureFonts(){if(!loaded){await loadTextFonts(n);loaded=true;}}
    // Work backwards so changes in range formatting cannot affect later ranges.
    for(const seg of segments.slice().reverse()) {
      await attempt(n,`text ${seg.start}:${seg.end}`,async()=>{
        const ts=await style(seg.textStyleId);
        const bindings={...(ts&&ts.boundVariables),...seg.boundVariables};
        const fields=Object.keys(bindings).filter(f=>textFields.has(f)&&f!=='paragraphSpacing'&&f!=='paragraphIndent');
        if(fields.length || (ts&&hasBindings(ts.boundVariables))) {
          await ensureFonts();
          if(ts&&hasBindings(ts.boundVariables)) await n.setRangeTextStyleIdAsync(seg.start,seg.end,'');
          for(const f of fields) { if(n.getRangeBoundVariable(seg.start,seg.end,f)!==null) {n.setRangeBoundVariable(seg.start,seg.end,f,null);stats.bindings++;} }
          // Retain the concrete typography reported by Figma before detaching.
          const setters={fontName:'setRangeFontName',fontSize:'setRangeFontSize',lineHeight:'setRangeLineHeight',letterSpacing:'setRangeLetterSpacing'};
          const getters={fontName:'getRangeFontName',fontSize:'getRangeFontSize',lineHeight:'getRangeLineHeight',letterSpacing:'getRangeLetterSpacing'};
          for(const [f,setter] of Object.entries(setters)) if(seg[f]!==undefined && seg[f]!==figma.mixed && !equal(n[getters[f]](seg.start,seg.end),seg[f])) n[setter](seg.start,seg.end,seg[f]);
        }
        if(Array.isArray(seg.fills)) {
          const ps=await style(seg.fillStyleId); let count=0;const baked=[];
          for(let i=0;i<seg.fills.length;i++){const p=await bakePaint(seg.fills[i],n,ps&&ps.paints&&ps.paints[i]);baked.push(p.value);count+=p.count;}
          if(count){await ensureFonts();if(ps&&typeof n.setRangeFillStyleIdAsync==='function')await n.setRangeFillStyleIdAsync(seg.start,seg.end,'');n.setRangeFills(seg.start,seg.end,baked);stats.bindings+=count;}
        }
      });
    }
    // Paragraph bindings exist at node scope, not on individual text substrings.
    const b=n.boundVariables||{};
    for(const f of ['paragraphSpacing','paragraphIndent']) if(b[f]&&n[f]!==figma.mixed) await attempt(n,f,async()=>{await ensureFonts();const v=originalParagraph[f];n.setBoundVariable(f,null);if(v!==figma.mixed&&n[f]!==v)n[f]=v;stats.bindings++;});
    for(const f of ['paragraphSpacing','paragraphIndent']) if(originalParagraph[f]!==figma.mixed&&typeof originalParagraph[f]==='number'&&n[f]!==originalParagraph[f]) await attempt(n,'restore '+f,async()=>{await ensureFonts();n[f]=originalParagraph[f];});
  }
  function captureTree(node) {
    return { node, kids: children(node).map(captureTree) };
  }
  async function detachTree(node) {
    if (node.type === 'INSTANCE') {
      if (ancestor(node, parent => parent.type === 'INSTANCE')) {
        warn(node, 'Detach', 'Select the outer instance to detach this instance');
        return node;
      }
      const frame = await attempt(node, 'Detach', () => node.detachInstance());
      if (!frame) return node;
      stats.detached++;
      node = frame;
    }
    for (const child of children(node)) await detachTree(child);
    return node;
  }
  function snapshot(t){const n=t.node; t.geometry={width:n.width,height:n.height,transform:clone(n.relativeTransform),x:n.x,y:n.y};for(const c of t.kids)snapshot(c);}
  async function unbind(t) {
    const n=t.node;
    if(isText(n)) await attempt(n,'text ranges',()=>bakeText(n));
    if(typeof n.setBoundVariable==='function') {
      for(const [f,a] of Object.entries(n.boundVariables||{})) {
        if(!a||composite.has(f))continue;
        if(isText(n)&&textFields.has(f)&&n.characters.length)continue;
        await attempt(n,`variable ${f}`,async()=>{
          if(isText(n)&&(textFields.has(f)||f==='characters'))await loadTextFonts(n);
          const old=n[f]; n.setBoundVariable(f,null);stats.bindings++;
          if(!dimensions.has(f)&&!limits.includes(f)&&f in n&&old!==undefined&&old!==figma.mixed&&!equal(n[f],old))n[f]=old;
        });
      }
    }
    if(!isText(n)||!n.characters.length)await attempt(n,'fills',()=>bakeArray(n,'fills','fillStyleId','paints','paint'));
    await attempt(n,'strokes',()=>bakeArray(n,'strokes','strokeStyleId','paints','paint'));
    await attempt(n,'effects',()=>bakeArray(n,'effects','effectStyleId','effects','setBoundVariableForEffect'));
    await attempt(n,'layout grids',()=>bakeArray(n,'layoutGrids','gridStyleId','layoutGrids','setBoundVariableForLayoutGrid'));
    for (const field of limits) {
      if (!(field in n) || (n[field] == null && !n.boundVariables?.[field])) continue;
      await attempt(n, field, () => {
        if (n.boundVariables?.[field]) n.setBoundVariable(field, null);
        n[field] = null;
        if (n[field] == null && !n.boundVariables?.[field]) stats.limits++;
      });
    }
    if (isAuto(n)) {
      if (n.type !== 'INSTANCE' && !ancestor(n, parent => parent.type === 'INSTANCE')) {
        await attempt(n, 'remove Auto Layout', () => {
          n.layoutMode = 'NONE';
          if (!isAuto(n)) stats.layouts++;
        });
      }
    }
    for(const c of t.kids)await unbind(c);
  }
  async function restore(t,externalAuto=false) {
    const n=t.node,g=t.geometry;
    await attempt(n,'restore geometry',()=>{
      if(!externalAuto && typeof n.resizeWithoutConstraints==='function' && typeof g.width==='number' && typeof g.height==='number' && (!close(n.width,g.width)||!close(n.height,g.height)) && !['GROUP','BOOLEAN_OPERATION','TRANSFORM_GROUP'].includes(n.type)) {
        // Text with Auto Width/Height must not be switched to fixed text boxes unnecessarily.
        if(!isText(n)||n.textAutoResize==='NONE'||n.textAutoResize==='TRUNCATE')n.resizeWithoutConstraints(g.width,g.height);
      }
      if(!externalAuto && g.transform && !equal(n.relativeTransform,g.transform)) n.relativeTransform=g.transform;
    });
    for(const c of t.kids) await restore(c,isAuto(n));
  }
  function verify(t) {
    const n = t.node;
    const paintHasBindings = paint => hasBindings(paint.boundVariables)
      || (paint.gradientStops || []).some(stop => hasBindings(stop.boundVariables));

    if (hasBindings(n.boundVariables)) warn(n, 'verification', 'Variable bindings remain');
    for (const field of ['fills', 'strokes', 'effects', 'layoutGrids']) {
      if (Array.isArray(n[field]) && n[field].some(paintHasBindings)) {
        warn(n, 'verification', field + ' bindings remain');
      }
    }
    if (isText(n) && n.characters.length) {
      try {
        const segments = n.getStyledTextSegments(['boundVariables', 'fills']);
        if (segments.some(seg => hasBindings(seg.boundVariables) || (seg.fills || []).some(paintHasBindings))) {
          warn(n, 'verification', 'Text range bindings remain');
        }
      } catch (e) {
        warn(n, 'verification', e);
      }
    }
    if (isAuto(n)) {
      stats.layoutsRemaining++;
      warn(n, 'verification', 'Auto Layout remains');
    }
    for (const field of limits) {
      if (n[field] != null || n.boundVariables?.[field]) warn(n, 'verification', field + ' remains');
    }
    for (const child of t.kids) verify(child);
  }

  const selection = Array.from(figma.currentPage.selection);
  if (!selection.length) return 'Выделите слои на холсте.';
  const ids = new Set(selection.map(n => n.id));
  const roots = selection.filter(n => !ancestor(n, p => ids.has(p.id)));
  if (detachInstances) {
    for (let index = 0; index < roots.length; index++) {
      roots[index] = await detachTree(roots[index]);
    }
    if (stats.detached) await attempt(figma.currentPage, 'restore selection', () => {
      figma.currentPage.selection = roots;
    });
  }
  const trees = roots.map(captureTree);
  for (const tree of trees) snapshot(tree);
  for (const tree of trees) await unbind(tree);
  for (const tree of trees) await restore(tree, isAuto(tree.node.parent));
  for (const tree of trees) verify(tree);

  const details = [];
  if (detachInstances) details.push(`Отсоединено инстансов · ${stats.detached}`);
  details.push(`Привязки · ${stats.bindings}`);
  details.push(`Auto Layout · ${stats.layouts}`);
  details.push(`Лимиты · ${stats.limits}`);
  if (stats.layoutsRemaining) details.push(`Auto Layout остался · ${stats.layoutsRemaining}`);
  if (errors.length) {
    console.warn('DS Unlock', errors);
    details.push(`Замечания · ${errors.length}. Подробности в консоли Figma.`);
  }
  return details.join('\n');
}

figma.skipInvisibleInstanceChildren = false;
figma.showUI(__html__, { width: 320, height: 285, themeColors: true });

let busy = false;
figma.ui.onmessage = async message => {
  const action = message?.action;
  const requestId = message?.requestId;
  if (!Number.isSafeInteger(requestId) || !['all', 'detach-all'].includes(action)) return;
  if (busy) {
    figma.ui.postMessage({ requestId, type: 'result', text: 'Предыдущее действие ещё выполняется.' });
    return;
  }
  busy = true;
  let text = 'Обработка прервана. Подробности в консоли Figma.';
  try {
    figma.ui.postMessage({ requestId, type: 'started' });
    text = await resetSelection(action);
  } catch (error) {
    console.error('DS Unlock', error);
  } finally {
    try {
      figma.commitUndo();
    } catch (error) {
      console.error('DS Unlock: commitUndo', error);
      text += '\nFigma не смогла сохранить шаг отмены.';
    }
    busy = false;
    figma.ui.postMessage({ requestId, type: 'result', text });
  }
};
