// Trace data © Loopover NRG 4x4 contributors, CC BY 4.0.
// https://github.com/Myles-Math-Research/loopover-nrg-4x4/blob/main/solutions.txt
// Blob faa858084097a33225317f0dfaa9359fd176d352. Original order, A–P displayed as 1–16.
// https://creativecommons.org/licenses/by/4.0/
const records = `BAEGNMPOJLIKFDHC LLDLDDRDRDLLDLDRDRDLLDLURUULDRURDRRURDL
BAMONDPCJLIKFEHG LLULUURURULLULURURULLULDRDDLURDRURRDRUL
BKLIOEPNJADCGMHF DDLDLLDRDLULULURDLULLDLUURURRURUURURUUR
DGEAPONMLKIJHCFB RRDRDDLDLDRRDRDLDLDRRDRULUURDLULDLLULDR
DIJKOPNELCBAGHFM DDRDRRDLDRURURULDRURRDRUULULLULUULULUUL
DOMAPCNBLKIJHGFE RRURUULULURRURULULURRURDLDDRULDLULLDLUR
EHGFADOMBPCNJLKI UURURRDRDRUURURDRDRUURULDLLURDLDRDDLDRU
EHGFAMOBDPCNLIKJ UULULLDLDLUULULDLDLUULURDRRULDRDLDDRDLU
ELGJKBADOPMNCHIF RRURUURDRULULULDRULUURULLDLDDLDLLDLDLLD
GFMHCLEJONIPKDAB UURUULUURRDLULDLDRURDRDDLDLURDDLLDRDLUL
GHOFCDABENKPMLIJ RRURRDRRDRRURRURURULULLDLDDRDRURDRDRURU
GNCPILEJKHMFABOD DDLDDRULDLLDDLDRULDDLULDRDLURRDLDRURDLU
GPINCBMDOHEFKJAL RRDRDDLDRDLDRURULDRRURULDLUURUULDLUULUU
GPMNCLAJOHEFKDIB RRDRDLURDDRURDRRDDRRULUULDRDLLUULLDRURD
JCKAHONEIBDLPGFM RRDRRULDRDDRRDRULDRRDLDRURDLUURDRULURDL
JIBDNMHOLAKCFEPG DDLDDRDDRDDLDDLDLDLULUURURRDRDLDRDRDLDL
JILKFOHMDBCANGPE LLULLDLLUURDLDRDRULURURRDRDLURRDDRURDLD
JILKPENGCDBAHMFO DDRDRRURDRURDLDLURDDLDLURULLDLLURULLULL
JILKPONMDABCHGFE DDRDRULDRRDLDRDDRRDDLULLURDRUULLUURDLDR
KFMHODABCNEPGLIJ RRURUURRUURRDRRURDLULDRURDLDLURDDLULDLD
KFMHOJELCNIPGBAD DDLDDLULDLURDLULURDLURDRUURDRDLDLDRURDL
KLIJFGHEDBCANOPM RRDRRDLDRDLURDLDLURDLURULLURURDRDRULURD
KLIJFMHODABCNEPG DDLDLLDDLLDDRDDLDRULURDLDRURULDRRULURUR
KLIJHEFGBACDPMNO LLULLURULURDLURURDLURDLDRRDLDLULULDRDLU
KLIJHOFMBCDAPGNE DDRDRRDDRRDDLDDRDLURULDRDLULURDLLURULUL
KNEPOBADCFIHGJML UURUURDRURDLURDRDLURDLULDDLULURURULDLUR
KNEPOLIJCFMHGDAB RRDRDDRRDDRRURRDRULDLURDRULULDRUULDLULU
LAKCFEPOIJBDNMHG LLULLDRULUULLULDRULLURULDLURDDLULDRDLUR
LBDIPOFMJCKAHGNE DDRDDLDDLDDRDDRDRDRURUULULLDLDRDLDLDRDR
LKJIHMFOBACDPENG RRDRRURRDDLURULULDRDLDLLULURDLLUULDLURU
LKJINGPECADBFOHM DDLDLLULDLULDRDRULDDRDRULURRDRRULURRURR
LKJINMPOBCDAFEHG DDLDLURDLLDRDLDDLLDDRURRULDLUURRUULDRDL
MLOJCPINGHEFKBAD RRDRDDRURDLDLDLURDLDDRDLLULUULULLULULLU
MPONJLKIBHCFADGE DDRDRRURURDDRDRURURDDRDLULLDRULURUULURD
MPONLIKJDHCFAEGB DDLDLLULULDDLDLULULDDLDRURRDLURULUURULD
OFCHABGDKPENILMJ UURUULDRURRUURULDRUURDRULURDLLURULDLURD
OHEFKDIBGPMNCLAJ RRURULDRUURDRURRUURRDLDDLURULLDDLLURDRU
OHIFKJALGPMNCBED RRURUULURULURDRDLURRDRDLULDDRDDLULDDLDD
ONEPKDABGFIHCLMJ DDLDDRDDLLURDRURULDLULUURURDLUURRULURDR
OPGNELIJMFKHCDAB RRDRRURRURRDRRDRDRDLDLLULUURURDRURURDRD`.split('\n');

const home = 'ABCDEFGHIJKLMNOP';
const steps = 39;

// Both modes use the same absolute positions as verification/tail.py.
// A (displayed as 1) selects the moving line again after every shift.
function movement(state, move) {
  const held = state.indexOf('A');
  const row = move === 'R' || move === 'L';
  const sign = move === 'R' || move === 'D' ? 1 : -1;
  const line = row ? Math.floor(held / 4) : held % 4;
  return { state, row, line, sign, move };
}

function shifted({ state, row, line, sign }) {
  const slot = i => row ? 4 * line + i : line + 4 * i;
  const next = [...state];
  for (let i = 0; i < 4; i++) next[slot((i + sign + 4) % 4)] = state[slot(i)];
  return next.join('');
}

// This checks a path, not optimality.
function replay(record) {
  let [state, word] = record.split(' ');
  if ([...state].sort().join('') !== home || !/^[RDLU]{39}$/.test(word)) {
    throw new Error('Invalid 4×4 record');
  }
  const frames = [];
  for (const move of word) {
    const frame = movement(state, move);
    frames.push(frame);
    state = shifted(frame);
  }
  if (state !== home) throw new Error('Trace does not reach home');
  frames.push({ state });
  return { frames, word };
}

const gold = '#ffd6a3';
const ice = '#c8e4ff';
const type = 'Manrope, "Segoe UI", sans-serif';
const pad = n => String(n).padStart(2, '0');

function line(ctx, x, y, u, v) {
  ctx.beginPath();
  ctx.moveTo(x, y);
  ctx.lineTo(u, v);
  ctx.stroke();
}

function disc(ctx, x, y, r, color) {
  ctx.beginPath();
  ctx.arc(x, y, r, 0, 2 * Math.PI);
  ctx.fillStyle = color;
  ctx.fill();
}

// One third of the original move string at a time. A fixed-width window keeps
// glyphs in place as the cursor advances and fits a narrow phone screen.
function drawWord(ctx, word, step, width, y) {
  const first = Math.min(2, Math.floor(step / 13)) * 13;
  const dx = Math.min(24, (width - 68) / 13);
  const x = width / 2;
  ctx.font = '12px ' + type;
  ctx.fillStyle = '#93aac4';
  ctx.fillText(pad(first + 1), x - 6.5 * dx - 15, y);
  ctx.fillText(pad(first + 13), x + 6.5 * dx + 15, y);
  ctx.font = '600 ' + Math.min(15, dx * 0.78) + 'px Consolas, monospace';
  for (let j = 0; j < 13; j++) {
    const i = j + first;
    const u = x + (j - 6) * dx;
    if (i === step) {
      disc(ctx, u, y - 0.5, Math.min(12, dx * 0.52), gold);
      ctx.fillStyle = '#131c2a';
    } else {
      ctx.fillStyle = i < step ? '#85c9ff' : '#92a1b8';
    }
    ctx.fillText(word[i], u, y);
  }
}

function geometry(w, h) {
  const side = Math.min(w - 58, h - 94, 350);
  return { side, left: (w - side) / 2, top: (h - 36 - side) / 2 };
}

// The same four points locate both the visible arrows and their touch targets.
function targets(state, side) {
  const held = state.indexOf('A');
  const x = (held % 4 + 0.5) * side / 4;
  const y = (Math.floor(held / 4) + 0.5) * side / 4;
  return [['L', -15, y], ['U', x, -15], ['D', x, side + 15], ['R', side + 15, y]];
}

function drawBoard(ctx, w, h, frame, phase, trace, step, zh) {
  const { state, row, line: band, sign } = frame;
  const done = state === home;
  const { side, left, top } = geometry(w, h);
  if (side < 40) return;
  const size = side / 4;
  const mid = side / 2;

  ctx.save();
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  if (trace) {
    drawWord(ctx, trace.word, step, w, h - 21);
  } else {
    const correct = [...state].filter((c, i) => c === home[i]).length;
    ctx.font = '500 14px ' + type;
    ctx.fillStyle = done ? gold : ice;
    ctx.fillText(correct + (zh ? ' / 16 归位   ·   参考解 39 步'
      : ' / 16 in place   ·   39-move solution'), w / 2, h - 21);
  }
  ctx.translate(left, top);
  const field = ctx.createRadialGradient(mid, mid, 0, mid, mid, side * 0.9);
  field.addColorStop(0, '#16365ca6');
  field.addColorStop(1, '#11284500');
  ctx.fillStyle = field;
  ctx.fillRect(-side, -side, side * 3, side * 3);

  if (!trace && !done) {
    for (const [move, x, y] of targets(state, side)) {
      disc(ctx, x, y, 12.5, '#1a324c');
      ctx.fillStyle = gold;
      ctx.font = 'bold 18px "Segoe UI Symbol", sans-serif';
      ctx.fillText('←↑↓→'['LUDR'.indexOf(move)], x, y);
    }
    const held = state.indexOf('A');
    ctx.fillStyle = '#69b8ff16';
    ctx.fillRect(0, Math.floor(held / 4) * size, side, size);
    ctx.fillRect((held % 4) * size, 0, size, side);
  } else if (!done) {
    // Draw both ends of the cyclic shift in one local coordinate system.
    ctx.save();
    if (!row) ctx.transform(0, 1, 1, 0, 0, 0);
    ctx.translate(mid, (band + 0.5) * size);
    ctx.scale(sign, 1);
    ctx.fillStyle = '#69b8ff20';
    ctx.fillRect(-mid, -size / 2, side, size);
    ctx.strokeStyle = '#99d6ff85';
    for (const y of [-size / 2, size / 2]) line(ctx, -mid, y, mid, y);
    ctx.strokeStyle = gold;
    ctx.lineCap = 'round';
    ctx.lineJoin = 'round';
    ctx.lineWidth = 1.8;
    for (const x of [-mid - 15, mid + 15]) {
      line(ctx, x - 7, 0, x + 7, 0);
      ctx.beginPath();
      ctx.moveTo(x + 1, -6);
      ctx.lineTo(x + 7, 0);
      ctx.lineTo(x + 1, 6);
      ctx.stroke();
    }
    ctx.restore();
  }

  ctx.lineWidth = 1;
  ctx.strokeStyle = done ? '#ffcf9866' : '#92b5e166';
  ctx.strokeRect(0, 0, side, side);
  ctx.strokeStyle = '#8eb4e23d';
  for (let i = 1; i < 4; i++) {
    line(ctx, i * size, 0, i * size, side);
    line(ctx, 0, i * size, side, i * size);
  }
  for (const x of [0, side]) {
    for (const y of [0, side]) disc(ctx, x, y, 2, done ? gold : ice);
  }

  ctx.beginPath();
  ctx.rect(0, 0, side, side);
  ctx.clip();
  ctx.font = '500 ' + size * 0.4 + 'px ' + type;
  function number(value, x, y, active) {
    if (value === 1) {
      disc(ctx, x, y, size * 0.365, '#ffce9544');
      disc(ctx, x, y, size * 0.316, gold);
      ctx.fillStyle = '#0c192c';
    } else {
      ctx.fillStyle = done ? gold : active ? '#fcfdff' : ice;
    }
    ctx.fillText(String(value), x, y + size * 0.014);
  }
  for (let p = 0; p < 16; p++) {
    const col = p % 4, r = Math.floor(p / 4);
    const value = state.charCodeAt(p) - 64;
    const active = !done && (row ? r : col) === band;
    const offset = active ? sign * phase : 0;
    const x = (col + 0.5 + (row ? offset : 0)) * size;
    const y = (r + 0.5 + (row ? 0 : offset)) * size;
    number(value, x, y, active);
    if (active && phase && (row ? col : r) === (sign > 0 ? 3 : 0)) {
      number(value, x - (row ? sign * side : 0), y - (row ? 0 : sign * side), true);
    }
  }
  ctx.restore();
}

function element(tag, text, cls) {
  const el = document.createElement(tag);
  if (text) el.textContent = text;
  if (cls) el.className = cls;
  return el;
}

let instance = 0;

export function mount({ canvas, controls, readout, zh, redraw, state = '' }) {
  const events = new AbortController();
  const { signal } = events;
  const id = 'loop-trace-' + ++instance + '-';
  const reduced = window.matchMedia('(prefers-reduced-motion: reduce)');
  const prevLabel = canvas.getAttribute('aria-label');
  const prevRole = canvas.getAttribute('role');
  const prevTab = canvas.getAttribute('tabindex');
  function restore(name, value) {
    if (value === null) canvas.removeAttribute(name);
    else canvas.setAttribute(name, value);
  }
  const pick = (cn, en) => zh ? cn : en;
  const direction = zh
    ? { R: '向右', D: '向下', L: '向左', U: '向上' }
    : { R: 'right', D: 'down', L: 'left', U: 'up' };
  let example = 30; // The README witness. Example numbers are solutions.txt line numbers.
  let trace = replay(records[example - 1]);
  let step = 0, phase = 0, running = false;
  let timer, raf;
  let manual = false, sliding = null;
  let trail = [trace.frames[0].state];
  let movesTaken = '';
  const current = () => trail[trail.length - 1];
  const saved = /^([1-9]|[1-3][0-9]|40)\.([0-9]|[1-3][0-9])\.([01])\.([LUDR]{0,1024})$/.exec(state);
  if (saved) {
    example = Number(saved[1]);
    step = Number(saved[2]);
    manual = saved[3] === '1';
    trace = replay(records[example - 1]);
    trail = [trace.frames[0].state];
    for (const move of saved[4]) {
      if (current() === home) break;
      trail.push(shifted(movement(current(), move)));
      movesTaken += move;
    }
  }

  const title = element('strong');
  const detail = element('small');
  readout.replaceChildren(title, element('br'), detail);
  const sliders = [];
  function slider(key, name, min, max, onInput) {
    const group = element('div');
    const pair = element('div', null, 'pair');
    const label = element('label', name);
    const input = element('input');
    const value = element('output');
    input.type = 'range';
    input.id = id + key;
    input.min = min;
    input.max = max;
    input.step = 1;
    label.htmlFor = input.id;
    value.setAttribute('for', input.id);
    value.setAttribute('aria-live', 'off');
    input.addEventListener('input', () => onInput(input.valueAsNumber), { signal });
    pair.append(label, value);
    group.append(pair, input);
    sliders.push(group);
    return n => {
      input.value = n;
      value.value = pad(n) + ' / ' + max;
      input.setAttribute('aria-valuetext', n + pick('，共 ', ' of ') + max);
    };
  }

  function choose(n) {
    example = n;
    movesTaken = '';
    trace = replay(records[n - 1]);
    trail = [trace.frames[0].state];
    seek(0);
  }
  const setExample = slider('example', pick('极值样例', 'Farthest board'), 1, records.length, choose);
  const setProgress = slider('step', pick('已完成步数', 'Moves completed'), 0, steps, seek);
  const actions = element('div', null, 'row');
  const moves = element('div', null, 'row');
  const edits = element('div', null, 'row');
  const modes = element('div', null, 'row');
  function button(parent, name, onClick) {
    const el = element('button', name);
    el.type = 'button';
    el.addEventListener('click', onClick, { signal });
    parent.append(el);
    return el;
  }
  const back = button(actions, pick('上一步', 'Back'), () => seek(step - 1));
  const play = button(actions, '', toggle);
  const next = button(actions, pick('下一步', 'Next'), () => seek(step + 1));
  const arrows = [...'LUDR'].map((move, i) => {
    const el = button(moves, '←↑↓→'[i], () => shift(move));
    el.setAttribute('aria-label', pick(direction[move] + '移一格', 'Move ' + direction[move]));
    return el;
  });
  const undo = button(edits, pick('撤销', 'Undo'), () => {
    if (trail.length > 1) trail.pop();
    movesTaken = movesTaken.slice(0, -1);
    seek(0);
  });
  const reset = button(edits, pick('重置', 'Reset'), () => {
    trail.length = 1;
    movesTaken = '';
    seek(0);
  });
  const mode = button(modes, '', () => {
    manual = !manual;
    layout();
    seek(0);
    if (manual) canvas.focus({ preventScroll: true });
    else mode.focus({ preventScroll: true });
  });
  button(modes, pick('随机一局', 'Random board'), () => {
    if (!manual) {
      manual = true;
      layout();
    }
    choose(1 + Math.floor(Math.random() * records.length));
    canvas.focus({ preventScroll: true });
  });

  const credit = element('small', pick('数据', 'Data') + ' (A–P → 1–16) · ');
  const source = element('a', 'Loopover NRG 4×4 contributors');
  source.href = 'https://github.com/Myles-Math-Research/loopover-nrg-4x4/blob/main/solutions.txt';
  const license = element('a', 'CC BY 4.0');
  license.href = 'https://creativecommons.org/licenses/by/4.0/';
  credit.append(source, ' · ', license);
  function layout() {
    canvas.setAttribute('role', manual ? 'group' : 'img');
    if (manual) canvas.setAttribute('tabindex', '0');
    else restore('tabindex', prevTab);
    mode.textContent = manual ? pick('看参考解', 'Solution') : pick('自己尝试', 'Try it');
    const panel = manual ? [moves, edits] : [...sliders, actions];
    controls.replaceChildren(...panel, modes, credit);
  }

  function update() {
    if (manual) {
      const solved = current() === home;
      const count = trail.length - 1;
      for (const arrow of arrows) arrow.disabled = solved;
      undo.disabled = reset.disabled = count === 0;
      const status = solved ? pick('已完成', 'Solved') : pick('第 ' + example + ' 局', 'Board ' + example);
      title.textContent = status + ' · ' + count + pick(' 步', count === 1 ? ' move' : ' moves');
      detail.textContent = solved
        ? pick('全部归位。可以再抽一局。', 'All home. Try another board.')
        : pick('点箭头移动金色 1 所在的行或列，按顺序排好 1 至 16。',
          'Use the arrows to shift the row or column of 1. Put 1–16 in order.');
      describe(current());
      return;
    }
    const done = step === steps;
    const { state, line, row, move } = trace.frames[step];
    setExample(example);
    setProgress(step);
    back.disabled = !step;
    next.disabled = done;
    play.textContent = running ? pick('暂停', 'Pause')
      : done ? pick('重播', 'Replay') : pick('播放', 'Play');
    if (done) {
      title.textContent = pick('39 步完成', '39 moves complete');
      detail.textContent = pick('终点已核对，1 至 16 依次归位。', 'Verified. All 16 numbers are home.');
    } else {
      const axis = zh ? '第 ' + (line + 1) + (row ? ' 行' : ' 列')
        : (row ? 'Row ' : 'Column ') + (line + 1);
      title.textContent = move + ' · ' + axis + pick('', ' moves ') + direction[move] + pick('移一格', '');
      detail.textContent = pick('每步只移动金色 1 所在的行或列。', 'Only the row or column holding 1 can move.');
    }
    describe(state);
  }

  function describe(state) {
    const labels = Array.from(state, c => c.charCodeAt(0) - 64);
    const rows = [0, 4, 8, 12].map(i => labels.slice(i, i + 4).join(', '));
    canvas.setAttribute('aria-label', title.textContent + ' · ' + rows.join(' / '));
  }

  function stop() {
    clearTimeout(timer);
    cancelAnimationFrame(raf);
    running = false;
    phase = 0;
    sliding = null;
  }
  function shift(move) {
    if (!manual || current() === home) return;
    stop();
    const frame = movement(current(), move);
    trail.push(shifted(frame));
    movesTaken += move;
    update();
    if (reduced.matches) return redraw();
    // Commit synchronously so fast taps and undo never lose a move.
    sliding = frame;
    const start = performance.now();
    function animate(now) {
      const t = Math.max(0, (now - start) / 145);
      if (t >= 1) {
        sliding = null;
        phase = 0;
      } else {
        phase = 1 - (1 - t) ** 3;
        raf = requestAnimationFrame(animate);
      }
      redraw();
    }
    raf = requestAnimationFrame(animate);
  }
  function seek(n) {
    stop();
    step = Math.max(0, Math.min(steps, n));
    update();
    redraw();
  }
  function finishMove() {
    phase = 0;
    step++;
    if (step === steps) running = false;
    update();
    redraw();
    if (running) schedule();
  }
  function schedule() {
    if (reduced.matches) {
      timer = setTimeout(finishMove, 720);
      return;
    }
    timer = setTimeout(() => {
      const start = performance.now();
      function tick(now) {
        const t = Math.max(0, (now - start) / 330);
        if (t >= 1) return finishMove();
        phase = t * t * (3 - 2 * t);
        redraw();
        raf = requestAnimationFrame(tick);
      }
      raf = requestAnimationFrame(tick);
    }, 390);
  }
  function toggle() {
    if (running) return seek(step + Math.round(phase));
    if (step === steps) step = 0;
    running = true;
    update();
    redraw();
    schedule();
  }
  document.addEventListener('visibilitychange', () => {
    if (document.hidden && running) seek(step + Math.round(phase));
    if (document.hidden && sliding) seek(0);
  }, { signal });
  function keyboard(event) {
    if (!manual || event.altKey || event.metaKey || event.ctrlKey) return;
    const move = { ArrowUp: 'U', ArrowDown: 'D', ArrowLeft: 'L', ArrowRight: 'R' }[event.key];
    if (!move) return;
    event.preventDefault();
    shift(move);
  }
  controls.addEventListener('keydown', keyboard, { signal });
  canvas.addEventListener('keydown', keyboard, { signal });
  canvas.addEventListener('click', event => {
    if (!manual || current() === home) return;
    const bounds = canvas.getBoundingClientRect();
    const { side, left, top } = geometry(bounds.width, bounds.height);
    const u = event.clientX - bounds.left - left, v = event.clientY - bounds.top - top;
    for (const [move, x, y] of targets(current(), side)) {
      if (Math.abs(x - u) <= 22 && Math.abs(y - v) <= 22) {
        shift(move);
        break;
      }
    }
  }, { signal });
  layout();
  update();

  return {
    state: () => [example,step,Number(manual),movesTaken.length <= 1024 ? movesTaken : ''].join('.'),
    draw(ctx, w, h) {
      const frame = manual ? sliding || { state: current() } : trace.frames[step];
      drawBoard(ctx, w, h, frame, phase, manual ? null : trace, step, zh);
    },
    destroy() {
      stop();
      events.abort();
      restore('aria-label', prevLabel);
      restore('role', prevRole);
      restore('tabindex', prevTab);
      controls.replaceChildren();
      readout.replaceChildren();
    }
  };
}
