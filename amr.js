/* ============================================================
   amr.js: simulators and games for AMR-Mastery and Lectures 7 and 8.
   Put <div data-amr="name"></div> in a page. They show IntelligentBot;
   data-robot="rover" (calc, stance, print, urdf, diff, wall) shows the Rover.
     sessions  the row of session numbers, with your progress
     term      a safe Linux terminal with missions
     calc      motor, speed and battery calculator
     stance    do the wheels touch the floor?
     print     print time and weight
     urdf      move a joint and watch the XML
     diff      two wheel speeds -> robot motion
     wall      tune a wall follower
     maze      program a maze with signs
     slam      odometry drift and LiDAR correction
     dock      tune camera docking
     pid       tune a motor speed controller
     match     matching game (content from the page)
   ============================================================ */
(function () {
  'use strict';
  function $$(s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); }
  function h(tag, attrs, kids) {
    var e = document.createElement(tag);
    Object.keys(attrs || {}).forEach(function (k) {
      if (k === 'class') e.className = attrs[k];
      else if (k === 'text') e.textContent = attrs[k];
      else if (k === 'html') e.innerHTML = attrs[k];
      else if (k.slice(0, 2) === 'on') e.addEventListener(k.slice(2), attrs[k]);
      else e.setAttribute(k, attrs[k]);
    });
    (kids || []).forEach(function (c) { e.appendChild(typeof c === 'string' ? document.createTextNode(c) : c); });
    return e;
  }
  function colours() {
    var s = getComputedStyle(document.documentElement);
    function v(n) { return s.getPropertyValue(n).trim(); }
    return { text: v('--text'), muted: v('--muted'), line: v('--border'), bg: v('--panel2'), panel: v('--panel'),
      blue: v('--accent'), green: v('--accent2'), gold: v('--gold'), red: v('--danger'), purple: v('--purple') };
  }
  function clamp(v, a, b) { return Math.max(a, Math.min(b, v)); }
  function wrap(a) { return Math.atan2(Math.sin(a), Math.cos(a)); }
  function btn(t, fn, ghost) { return h('button', { type: 'button', class: 'wbtn' + (ghost ? ' ghost' : ''), text: t, onclick: fn }); }
  function row(kids) { return h('div', { class: 'w-row' }, kids); }
  function slider(o, k, label, min, max, step, unit, fn) {
    var out = h('b', { text: o[k] + (unit || '') });
    var inp = h('input', { type: 'range', min: min, max: max, step: step, value: o[k], 'aria-label': label });
    inp.addEventListener('input', function () { o[k] = parseFloat(inp.value); out.textContent = o[k] + (unit || ''); if (fn) fn(); });
    var el = h('label', { class: 'wslider' }, [h('span', { text: label }), inp, out]);
    el.set = function (v) { inp.value = o[k] = v; out.textContent = v + (unit || ''); if (fn) fn(); };
    return el;
  }
  function reads(list) {
    var box = h('div', { class: 'wread' }), cells = {};
    list.forEach(function (p) { cells[p[0]] = h('b', { text: '–' }); box.appendChild(h('div', {}, [h('span', { text: p[1] }), cells[p[0]]])); });
    box.put = function (k, t, ok) { cells[k].textContent = t; if (ok != null) cells[k].style.setProperty('color', ok ? 'var(--accent2)' : 'var(--danger)', 'important'); };
    return box;
  }
  function shell(root, title, hint) {
    root.classList.add('sim');
    var body = h('div', { class: 'sim-b' }, hint ? [h('p', { class: 'sim-hint', html: hint })] : []);
    root.appendChild(h('div', { class: 'sim-h' }, [h('span', { class: 'sim-tag', text: '🧪 Try it' }), h('span', { class: 'sim-title', text: title })]));
    root.appendChild(body);
    return body;
  }
  function canvas(w, hh, label) {
    var c = h('canvas', { role: 'img', 'aria-label': label || 'simulation' }), d = Math.min(2, window.devicePixelRatio || 1);
    c.width = w * d; c.height = hh * d; c.style.cssText = 'width:100%;max-width:' + w + 'px;display:block;margin:8px auto;border-radius:12px;touch-action:manipulation';
    var x = c.getContext('2d'); x.scale(d, d); c.g = x; c.W = w; c.H = hh;
    c.clear = function (col) { x.fillStyle = col || colours().bg; x.fillRect(0, 0, w, hh); };
    return c;
  }
  function text(g, t, x, y, col, size, align) { g.fillStyle = col; g.font = '600 ' + (size || 12) + 'px Inter, sans-serif'; g.textAlign = align || 'left'; g.fillText(t, x, y); }
  function line(g, pts, col, w, dash) {
    g.save(); g.strokeStyle = col; g.lineWidth = w || 2; g.setLineDash(dash || []); g.beginPath();
    pts.forEach(function (p, i) { if (i) g.lineTo(p[0], p[1]); else g.moveTo(p[0], p[1]); }); g.stroke(); g.restore();
  }
  /* the robot from above; x right, y up in the simulation = th measured counter-clockwise */
  function robot(g, x, y, th, size, col) {
    var c = colours(); g.save(); g.translate(x, y); g.rotate(-th);
    g.fillStyle = c.text; g.fillRect(-size * .3, -size * .62, size * .6, size * .2); g.fillRect(-size * .3, size * .42, size * .6, size * .2);
    g.fillStyle = col || c.blue; g.beginPath(); g.rect(-size * .55, -size * .45, size * 1.1, size * .9); g.fill();
    g.fillStyle = '#fff'; g.beginPath(); g.arc(size * .3, 0, size * .15, 0, 7); g.fill(); g.restore();
  }
  function loop(root, fn) {
    var seen = !('IntersectionObserver' in window), last = 0;
    if (!seen) new IntersectionObserver(function (e) { seen = e[0].isIntersecting; }).observe(root);
    (function f(t) { var dt = Math.min(.05, (t - last) / 1000 || 0); last = t; if (seen) fn(dt); requestAnimationFrame(f); })(0);
  }
  var A = {};
  function rover(root) { return root.getAttribute('data-robot') === 'rover'; }

  /* ------------------------------------------------ session row */
  var SESSIONS = [['01-setup', 'Set up and Linux'], ['02-ros-topics', 'Nodes and topics'], ['03-ros-services', 'Parameters and services'],
    ['04-plan', 'Plan the robot'], ['05-cad', 'Draw it in Fusion'], ['06-print', '3D print it'], ['07-urdf', 'URDF, TF and RViz'],
    ['08-gazebo', 'Gazebo and driving'], ['09-sensors', 'Sensors and behaviours'], ['10-maze', 'Solve a QR maze'],
    ['11-slam', 'Mapping and localisation'], ['12-nav2', 'Nav2, patrol and docking'], ['13-hardware', 'Build the electronics'],
    ['14-real-robot', 'The real robot']];
  A.sessions = function (root) {
    root.classList.add('amr-row');
    SESSIONS.forEach(function (s, i) {
      var file = 'AMR' + s[0] + '.html', here = location.pathname.split('/').pop() === file, done = {}, total = 0;
      try { done = JSON.parse(localStorage.getItem('lab:' + file)) || {}; total = +localStorage.getItem('amr:n:' + file) || 0; } catch (e) { /* private window */ }
      var n = Object.keys(done).filter(function (k) { return done[k]; }).length;
      root.appendChild(h('a', { href: file, class: (here ? 'here ' : '') + (total && n >= total ? 'done' : n ? 'begun' : ''), title: s[1] + (total ? ': ' + n + ' of ' + total + ' steps' : '') , 'aria-label': 'Session ' + (i + 1) + ': ' + s[1]}, [String(i + 1)]));
      if (here) try { localStorage.setItem('amr:n:' + file, $$('.step').length); } catch (e) { /* private window */ }
    });
  };

  /* ------------------------------------------------ Linux terminal */
  A.term = function (root) {
    var body = shell(root, 'A safe Linux terminal', 'Nothing here can break your computer. Finish the missions. Type <code>help</code> if you are stuck.');
    var fs = { home: { student: { 'notes.txt': 'Robots are fun\n', Documents: {} } } }, cwd = ['home', 'student'], hist = [], at = 0;
    var missions = [
      ['Show where you are', function (c) { return c === 'pwd'; }],
      ['Make a folder called <code>rover_ws</code>', function () { return dir(['home', 'student', 'rover_ws']); }],
      ['Go into it', function () { return cwd.join('/') === 'home/student/rover_ws'; }],
      ['Make <code>src/my_robot</code> in one command', function (c) { return /^mkdir -p /.test(c) && dir(['home', 'student', 'rover_ws', 'src', 'my_robot']); }],
      ['Write <code>hello</code> into a file <code>readme.txt</code>', function () { return Object.keys(fs.home.student.rover_ws || {}).some(function (k) { return k === 'readme.txt' && /hello/.test(fs.home.student.rover_ws[k]); }); }],
      ['Read the file', function (c) { return /^cat .*readme/.test(c); }],
      ['Go back to your home folder', function () { return cwd.length === 2; }]];
    var now = 0, goal = h('p', { class: 'amr-goal' }), log = h('pre', { class: 'amr-term', 'aria-live': 'polite' });
    var prompt = h('span', {}), inp = h('input', { type: 'text', spellcheck: 'false', autocapitalize: 'off', autocomplete: 'off', 'aria-label': 'Terminal command' });
    function get(p) { return p.reduce(function (o, k) { return o && typeof o === 'object' && Object.prototype.hasOwnProperty.call(o, k) ? o[k] : undefined; }, fs); }
    function dir(p) { var o = get(p); return !!o && typeof o === 'object'; }
    function path(s) {
      var p = s[0] === '/' ? [] : s[0] === '~' ? ['home', 'student'] : cwd.slice();
      s.replace(/^~/, '').split('/').forEach(function (k) { if (k === '..') p.pop(); else if (k && k !== '.') p.push(k); });
      return p;
    }
    function nice() { return '/' + cwd.join('/').replace(/^home\/student/, '~'); }
    function put(p, v) { var o = get(p.slice(0, -1)); if (!o || typeof o !== 'object') throw 'No such folder'; o[p[p.length - 1]] = v; }
    var C = {
      help: function () { return 'pwd  ls  cd  mkdir  touch  echo  cat  cp  mv  rm  clear\nTry: echo hello > file.txt'; },
      pwd: function () { return '/' + cwd.join('/'); },
      ls: function (a) { var o = get(path(a[0] || '.')); if (!o) throw 'No such folder'; return typeof o === 'string' ? a[0] : Object.keys(o).map(function (k) { return typeof o[k] === 'object' ? k + '/' : k; }).join('  '); },
      cd: function (a) { var p = path(a[0] || '~'); if (!dir(p)) throw 'No such folder: ' + a[0]; cwd = p; return ''; },
      mkdir: function (a) {
        var deep = a[0] === '-p'; if (deep) a = a.slice(1); if (!a.length) throw 'mkdir needs a name';
        a.forEach(function (n) { var p = path(n); for (var i = deep ? 1 : p.length; i <= p.length; i++) if (get(p.slice(0, i)) === undefined) put(p.slice(0, i), {}); else if (!deep) throw 'It already exists: ' + n; }); return '';
      },
      touch: function (a) { if (!a[0]) throw 'touch needs a name'; a.forEach(function (n) { if (get(path(n)) === undefined) put(path(n), ''); }); return ''; },
      cat: function (a) { var o = get(path(a[0] || '')); if (typeof o !== 'string') throw 'No such file'; return o.replace(/\n$/, ''); },
      cp: function (a) { if (a.length < 2) throw 'cp needs two names'; if (a[0] === '-r') a = a.slice(1); var o = get(path(a[0])), q = path(a[1]); if (o === undefined) throw 'No such file'; if (dir(q)) q.push(a[0].split('/').pop()); put(q, JSON.parse(JSON.stringify(o))); return ''; },
      mv: function (a) { var p = path(a[0] || ''); C.cp(a); delete get(p.slice(0, -1))[p[p.length - 1]]; return ''; },
      rm: function (a) { var r = /^-r/.test(a[0]); if (r) a = a.slice(1); var p = path(a[0] || ''); if (get(p) === undefined || p.length < 3) throw 'Cannot remove that'; if (dir(p) && !r) throw 'It is a folder: use rm -r'; delete get(p.slice(0, -1))[p[p.length - 1]]; return ''; }
    };
    function show() {
      goal.innerHTML = now < missions.length ? '🎯 Mission ' + (now + 1) + ' of ' + missions.length + ': ' + missions[now][0] : '🏆 All missions done. You can use a Linux terminal.';
      prompt.textContent = 'student@robot:' + nice().replace(/^\/~/, '~') + '$ ';
    }
    function run(s) {
      s = s.trim(); log.textContent += prompt.textContent + s + '\n'; if (!s) return;
      hist.push(s); at = hist.length;
      var m = /^echo\s+(.*?)\s*(>>?)\s*(\S+)$/.exec(s), w = s.split(/\s+/), o = '';
      try {
        if (m) { var p = path(m[3]); put(p, (m[2] === '>>' ? get(p) || '' : '') + m[1].replace(/^(["'])(.*)\1$/, '$2') + '\n'); }
        else if (w[0] === 'echo') o = s.slice(5).replace(/^(["'])(.*)\1$/, '$2');
        else if (w[0] === 'clear') log.textContent = '';
        else if (Object.prototype.hasOwnProperty.call(C, w[0])) o = C[w[0]](w.slice(1));
        else o = w[0] + ': command not found';
      } catch (e) { o = typeof e === 'string' ? e : 'That did not work'; }
      if (o) log.textContent += o + '\n';
      if (now < missions.length && missions[now][1](s)) now++;
      show(); log.scrollTop = 1e6;
    }
    inp.addEventListener('keydown', function (e) {
      if (e.key === 'Enter') { run(inp.value); inp.value = ''; }
      if (e.key === 'ArrowUp' && at > 0) { inp.value = hist[--at]; e.preventDefault(); }
      if (e.key === 'ArrowDown') { at = Math.min(hist.length, at + 1); inp.value = hist[at] || ''; }
    });
    body.appendChild(goal); body.appendChild(log); body.appendChild(h('label', { class: 'amr-in' }, [prompt, inp])); show();
  };

  /* ------------------------------------------------ calculator */
  A.calc = function (root) {
    var body = shell(root, 'Will it move?', 'Change a number. Red means: choose another motor, wheel or battery.');
    var small = rover(root), volt = small ? 7.4 : 11.1;
    var o = small ? { m: 1.1, deg: 5, d: 66, rpm: 200, tq: 0.08, ah: 2.2, w: 12 } : { m: 3.4, deg: 5, d: 68, rpm: 200, tq: 0.5, ah: 3.3, w: 54 };
    var R = reads([['t', 'Torque each wheel needs'], ['v', 'Top speed'], ['i', 'Battery current'], ['b', 'Driving time']]);
    function upd() {
      var r = o.d / 2000, need = o.m * 9.81 * (Math.sin(o.deg * Math.PI / 180) + 0.05) * r / 2 + o.m * 0.5 * r / 2, v = o.rpm / 60 * Math.PI * o.d / 1000, i = o.w / volt;
      R.put('t', need.toFixed(small ? 3 : 2) + ' N·m', need * 2 < o.tq); R.put('v', v.toFixed(2) + ' m/s', v >= 0.5); R.put('i', i.toFixed(1) + ' A'); R.put('b', Math.round(o.ah * .8 / i * 60) + ' min', o.ah * .8 / i > .5);
    }
    [['m', 'Robot + load', .5, 15, .1, ' kg'], ['deg', 'Steepest ramp', 0, 20, 1, '°'], ['d', 'Wheel diameter', 40, 150, 1, ' mm'], ['rpm', 'Motor speed', 30, 500, 10, ' RPM'],
      ['tq', 'Motor torque (datasheet)', small ? .02 : .05, small ? .5 : 3, small ? .01 : .05, ' N·m'], ['ah', 'Battery', 1, 10, .1, ' Ah'], ['w', 'Power used', 5, 150, 1, ' W']].forEach(function (s) { body.appendChild(slider(o, s[0], s[1], s[2], s[3], s[4], s[5], upd)); });
    body.appendChild(R); upd();
  };

  /* ------------------------------------------------ stance */
  A.stance = function (root) {
    if (rover(root)) return lean(root);
    var body = shell(root, 'Do the wheels touch the floor?', 'The motor shaft and the castors decide if the robot can drive. Find a setting where all of them touch.');
    var o = { r: 30, a: 21.5, c: 12.5 }, c = canvas(620, 210, 'Side view of the robot'), msg = h('p', { class: 'amr-goal' });
    function upd() {
      var g = c.g, k = colours(), s = 1.7, ground = 178, wheel = o.r - o.a, low = Math.max(wheel, o.c), y = ground - low * s, X = 310; c.clear();
      line(g, [[20, ground], [600, ground]], k.muted, 2);
      g.fillStyle = k.blue; g.globalAlpha = .3; g.fillRect(X - 115 * s, y - 70 * s, 230 * s, 70 * s); g.globalAlpha = 1; g.strokeStyle = k.blue; g.strokeRect(X - 115 * s, y - 70 * s, 230 * s, 70 * s);
      [-85, 85].forEach(function (x) { g.fillStyle = k.gold; g.fillRect(X + x * s - 8, y, 16, (o.c - 6) * s); g.beginPath(); g.arc(X + x * s, y + (o.c - 5) * s, 5 * s, 0, 7); g.fill(); });
      g.fillStyle = k.text; g.globalAlpha = .8; g.beginPath(); g.arc(X, y - o.a * s, o.r * s, 0, 7); g.fill(); g.globalAlpha = 1; g.fillStyle = k.bg; g.beginPath(); g.arc(X, y - o.a * s, 5, 0, 7); g.fill();
      text(g, 'floor gap ' + low.toFixed(1) + ' mm', 24, ground - 8, k.muted, 12);
      var d = wheel - o.c;
      msg.textContent = Math.abs(d) <= .5 ? '✅ Everything touches. Clearance = wheel radius − shaft height = ' + wheel.toFixed(1) + ' mm.' : d < 0 ? '❌ The wheels hang ' + (-d).toFixed(1) + ' mm in the air. They spin and nothing moves.' : '❌ The castors are ' + d.toFixed(1) + ' mm too short. The robot rocks on its wheels.';
    }
    body.appendChild(c); body.appendChild(msg);
    body.appendChild(slider(o, 'r', 'Wheel radius', 25, 50, .5, ' mm', upd)); body.appendChild(slider(o, 'a', 'Motor shaft above the chassis floor', 10, 35, .5, ' mm', upd)); body.appendChild(slider(o, 'c', 'Castor height', 5, 25, .5, ' mm', upd)); upd();
  };

  /* the Rover has one caster at the back: a wrong one does not lift a wheel, it tilts the robot */
  function lean(root) {
    var body = shell(root, 'How high must the caster be?', 'The Rover stands on two wheels and one caster. Make it level, so the LiDAR looks straight ahead.');
    var o = { r: 33, a: 20, c: 8 }, c = canvas(620, 230, 'Rover from the side'), msg = h('p', { class: 'amr-goal' });
    function upd() {
      var g = c.g, k = colours(), s = 2.3, ground = 205, X = 330, d = o.a + o.c - o.r, t = Math.atan(d / 100), up = o.r + 40 - o.a + 17; c.clear();
      line(g, [[20, ground], [600, ground]], k.muted, 2);
      g.save(); g.translate(X, ground - o.r * s); g.rotate(t);
      g.fillStyle = k.blue; g.globalAlpha = .3; g.fillRect(-120 * s, (o.a - 40) * s, 160 * s, 40 * s); g.globalAlpha = 1; g.strokeStyle = k.blue; g.strokeRect(-120 * s, (o.a - 40) * s, 160 * s, 40 * s);
      g.fillStyle = k.purple; g.fillRect(-70 * s, (o.a - 72) * s, 60 * s, 30 * s); line(g, [[-10 * s, (o.a - 57) * s], [300, (o.a - 57) * s]], k.red, 2, [6, 5]);
      g.fillStyle = k.gold; g.fillRect(-100 * s - 8, o.a * s, 16, Math.max(0, o.c - 8) * s); g.beginPath(); g.arc(-100 * s, (o.a + o.c - 5) * s, 5 * s, 0, 7); g.fill();
      g.restore();
      g.fillStyle = k.text; g.globalAlpha = .8; g.beginPath(); g.arc(X, ground - o.r * s, o.r * s, 0, 7); g.fill(); g.globalAlpha = 1;
      var deg = Math.abs(t * 180 / Math.PI).toFixed(1);
      msg.textContent = Math.abs(d) <= .5 ? '✅ Level. Caster = wheel radius − shaft height = ' + (o.r - o.a).toFixed(1) + ' mm.' : d > 0 ? '❌ Nose down ' + deg + '°. The LiDAR sees the floor after ' + (up / Math.tan(t) / 1000).toFixed(1) + ' m and thinks it is a wall.' : '❌ Nose up ' + deg + '°. The LiDAR looks over low obstacles.';
    }
    body.appendChild(c); body.appendChild(msg);
    body.appendChild(slider(o, 'r', 'Wheel radius', 25, 45, .5, ' mm', upd)); body.appendChild(slider(o, 'a', 'Motor shaft above the chassis floor', 10, 30, .5, ' mm', upd)); body.appendChild(slider(o, 'c', 'Caster height', 5, 30, .5, ' mm', upd)); upd();
  }

  /* ------------------------------------------------ printing */
  A.print = function (root) {
    var body = shell(root, 'Print time and weight', 'An estimate for the chassis. It starts from a real slicer result: ' + (rover(root) ? '102 g and 8 hours.' : '301 g and 26 hours.'));
    var b = rover(root) ? { g: 102, t: 8.2, l: .28, w: 3 } : { g: 301, t: 26, l: .2, w: 2 };
    var o = { l: b.l, i: 20, w: b.w, s: 60 }, R = reads([['g', 'Plastic'], ['t', 'Time'], ['c', 'Cost at £18/kg'], ['q', 'Good for']]);
    function upd() {
      var g = b.g * (.62 * o.w / b.w + .25 + .13 * o.i / 20), t = b.t * (g / b.g) * (b.l / o.l) * (.35 + .65 * 60 / o.s);
      R.put('g', Math.round(g) + ' g'); R.put('t', t.toFixed(0) + ' h'); R.put('c', '£' + (g * .018).toFixed(2));
      R.put('q', o.w < 2 || o.i < 10 ? 'looking at, not driving' : o.l < .16 ? 'smooth parts' : o.i > 50 ? 'more than you need' : 'a robot chassis');
    }
    body.appendChild(slider(o, 'l', 'Layer height', .12, .28, .04, ' mm', upd)); body.appendChild(slider(o, 'i', 'Infill', 5, 80, 5, ' %', upd)); body.appendChild(slider(o, 'w', 'Walls', 1, 4, 1, '', upd)); body.appendChild(slider(o, 's', 'Speed', 30, 200, 10, ' mm/s', upd)); body.appendChild(R); upd();
  };

  /* ------------------------------------------------ URDF joint */
  A.urdf = function (root) {
    var body = shell(root, 'Move a joint, read its XML', (rover(root) ? 'The base frame is on the wheel axle.' : 'The base frame is in the middle of the chassis floor.') + ' Put the LiDAR in the dashed circle, facing forwards.');
    var small = rover(root), B = small ? { x: -.12, l: .16, w: .11, z: -.02, h: .04 } : { x: -.115, l: .23, w: .21, z: 0, h: .1 };
    var o = { x: small ? .02 : -.06, y: .04, z: small ? .08 : .05, yaw: 90 }, T = small ? { x: -.04, y: 0, z: .038 } : { x: .028, y: 0, z: .112 }, c = canvas(640, 250, 'Robot from above and from the side'), pre = h('pre', { class: 'amr-term' }), msg = h('p', { class: 'amr-goal' });
    function upd() {
      var g = c.g, k = colours(), s = 800, X = 160, Y = 125, X2 = 480, Y2 = 200, a = o.yaw * Math.PI / 180; c.clear();
      text(g, 'From above', 12, 20, k.muted); text(g, 'From the side', 330, 20, k.muted);
      g.strokeStyle = k.blue; g.lineWidth = 2; g.strokeRect(X + B.x * s, Y - B.w / 2 * s, B.l * s, B.w * s); g.strokeRect(X2 + B.x * s, Y2 - (B.z + B.h) * s, B.l * s, B.h * s);
      [[X, Y, 'y'], [X2, Y2, 'z']].forEach(function (p) { line(g, [[p[0], p[1]], [p[0] + 34, p[1]]], '#e5484d', 3); line(g, [[p[0], p[1]], [p[0], p[1] - 34]], p[2] === 'y' ? '#30a46c' : '#3e63dd', 3); text(g, 'x', p[0] + 37, p[1] + 4, k.muted, 11); text(g, p[2], p[0] - 3, p[1] - 38, k.muted, 11); });
      g.setLineDash([4, 4]); g.strokeStyle = k.gold; g.beginPath(); g.arc(X + T.x * s, Y - T.y * s, 30, 0, 7); g.stroke(); g.strokeRect(X2 + T.x * s - 28, Y2 - T.z * s - 14, 56, 28); g.setLineDash([]);
      g.fillStyle = k.purple; g.globalAlpha = .75; g.beginPath(); g.arc(X + o.x * s, Y - o.y * s, 26, 0, 7); g.fill(); g.fillRect(X2 + o.x * s - 26, Y2 - o.z * s - 12, 52, 24); g.globalAlpha = 1;
      line(g, [[X + o.x * s, Y - o.y * s], [X + o.x * s + 26 * Math.cos(a), Y - o.y * s - 26 * Math.sin(a)]], '#fff', 3);
      pre.textContent = '<joint name="lidar_joint" type="fixed">\n  <parent link="base_link"/>\n  <child link="lidar_link"/>\n  <origin xyz="' + [o.x, o.y, o.z].map(function (v) { return +v.toFixed(3); }).join(' ') + '" rpy="0 0 ' + +(a.toFixed(3)) + '"/>\n</joint>';
      var ok = Math.abs(o.x - T.x) < .005 && Math.abs(o.y) < .005 && Math.abs(o.z - T.z) < .006 && o.yaw === 0;
      msg.textContent = ok ? '✅ Perfect. Metres for xyz, radians for rpy.' : 'x = forwards, y = left, z = up. Metres and radians.';
    }
    body.appendChild(c);
    [['x', -.12, .12, .002, ' m'], ['y', -.1, .1, .002, ' m'], ['z', 0, .16, .002, ' m'], ['yaw', -180, 180, 15, '°']].forEach(function (s) { body.appendChild(slider(o, s[0], s[0], s[1], s[2], s[3], s[4], upd)); });
    body.appendChild(pre); body.appendChild(msg); upd();
  };

  /* ------------------------------------------------ differential drive */
  A.diff = function (root) {
    var body = shell(root, 'Two wheels steer the robot', 'Make it drive straight, turn on the spot, and drive a circle.');
    var o = { l: 4, r: 8 }, p = { x: 320, y: 150, t: 0 }, trail = [], c = canvas(640, 280, 'Robot from above'), R = reads([['v', 'v = r (R + L) ÷ 2'], ['w', 'ω = r (R − L) ÷ b'], ['q', 'Turning radius']]);
    var sl = slider(o, 'l', 'Left wheel', -15, 15, .5, ' rad/s'), sr = slider(o, 'r', 'Right wheel', -15, 15, .5, ' rad/s');
    function set(l, r) { return function () { sl.set(l); sr.set(r); }; }
    body.appendChild(c); body.appendChild(sl); body.appendChild(sr);
    body.appendChild(row([btn('Straight', set(8, 8)), btn('On the spot', set(-5, 5)), btn('Circle', set(5, 10)), btn('Stop', set(0, 0), true), btn('↺ Reset', function () { p = { x: 320, y: 150, t: 0 }; trail = []; }, true)])); body.appendChild(R);
    var rad = rover(root) ? .033 : .034, base = rover(root) ? .138 : .18;
    loop(root, function (dt) {
      var v = rad * (o.r + o.l) / 2, w = rad * (o.r - o.l) / base, k = colours(), g = c.g;
      p.t += w * dt; p.x += v * Math.cos(p.t) * dt * 200; p.y -= v * Math.sin(p.t) * dt * 200; p.x = (p.x + 640) % 640; p.y = (p.y + 280) % 280;
      trail.push([p.x, p.y]); if (trail.length > 900) trail.shift();
      c.clear(); g.fillStyle = k.green; trail.forEach(function (q) { g.fillRect(q[0] - 1, q[1] - 1, 2, 2); }); robot(g, p.x, p.y, p.t, 40);
      R.put('v', v.toFixed(2) + ' m/s'); R.put('w', w.toFixed(2) + ' rad/s'); R.put('q', Math.abs(w) < .01 ? 'straight' : Math.abs(v / w).toFixed(2) + ' m');
    });
  };

  /* ------------------------------------------------ wall follower */
  A.wall = function (root) {
    var body = shell(root, 'Tune a wall follower', 'Keep the robot on the dashed line. Try angle gain 0 first: why does it swing?');
    var o = { d: 3, a: 0 }, p, c = canvas(640, 240, 'Robot following a wall'), R = reads([['e', 'Distance to the wall'], ['m', 'Biggest error after the start']]), worst, S = 100;
    function top(x) { return 2.05 + (x > 2.6 ? Math.max(-.45, -(x - 2.6) * .6) : 0) + (x > 4.4 ? Math.min(.45, (x - 4.4) * .6) : 0); }
    function reset() { p = { x: .2, y: 1.3, t: 0 }; worst = 0; trail = []; } var trail = []; reset();
    body.appendChild(c); body.appendChild(slider(o, 'd', 'Distance gain', 0, 10, .5, '', reset)); body.appendChild(slider(o, 'a', 'Angle gain', 0, 6, .25, '', reset)); body.appendChild(row([btn('↺ Start again', reset, true)])); body.appendChild(R);
    loop(root, function (dt) {
      var k = colours(), g = c.g, slope = Math.atan((top(p.x + .02) - top(p.x - .02)) / .04), d = (top(p.x) - p.y) * Math.cos(slope), e = d - .45;
      var w = clamp(o.d * e + o.a * wrap(slope - p.t), -2, 2); p.t += w * dt; p.x += .4 * Math.cos(p.t) * dt; p.y += .4 * Math.sin(p.t) * dt;
      if (p.x > .9) worst = Math.max(worst, Math.abs(e)); trail.push([p.x * S, 235 - p.y * S]);
      if (p.x > 6.3 || p.x < 0 || p.y > top(p.x) || p.y < -.1) { var keep = worst; reset(); worst = keep * 0; }
      c.clear(); g.save(); if (rover(root)) { g.translate(0, 240); g.scale(1, -1); } var wl = [], tl = []; for (var x = 0; x <= 6.4; x += .05) { wl.push([x * S, 235 - top(x) * S]); tl.push([x * S, 235 - (top(x) - .45) * S]); }
      line(g, wl, k.text, 6); line(g, tl, k.gold, 2, [6, 6]); if (trail.length > 1) line(g, trail, k.green, 2); robot(g, p.x * S, 235 - p.y * S, p.t, 24); g.restore();
      R.put('e', d.toFixed(2) + ' m', Math.abs(e) < .08); R.put('m', (worst * 100).toFixed(0) + ' cm', worst < .12);
    });
  };

  /* ------------------------------------------------ maze */
  A.maze = function (root) {
    var body = shell(root, 'Program the maze with signs', 'The robot drives until it meets a wall, reads the sign there and obeys. Click a sign to change it. Get the robot to the 🏁 and stop it there.');
    var M = ['###########', '#....##...#', '####.##.###', '####.##.###', '####.##.###', '#.......###', '###########'];
    var signs = { '1,4': 0, '5,4': 0, '5,7': 0, '1,7': 0, '1,9': 0, '5,1': 0 }, K = ['left', 'right', 'stop'], I = ['⬅', '➡', '✋'], D = [[0, 1], [1, 0], [0, -1], [-1, 0]];
    var c = canvas(616, 392, 'Maze'), S = 56, p, running = false, wait, turns, msg = h('p', { class: 'amr-goal', text: 'Choose the signs, then press Run.' });
    function reset() { p = { r: 1, c: 1, d: 0, f: 0 }; running = false; wait = turns = 0; } reset();
    c.addEventListener('click', function (e) {
      var b = c.getBoundingClientRect(), k = Math.floor((e.clientY - b.top) / b.height * 7) + ',' + Math.floor((e.clientX - b.left) / b.width * 11);
      if (k in signs && !running) signs[k] = (signs[k] + 1) % 3;
    });
    body.appendChild(c); body.appendChild(row([btn('▶ Run', function () { reset(); running = true; msg.textContent = 'Driving…'; }), btn('↺ Reset', function () { reset(); msg.textContent = 'Choose the signs, then press Run.'; }, true)])); body.appendChild(msg);
    function end(t) { running = false; msg.textContent = t; }
    loop(root, function (dt) {
      var g = c.g, k = colours(), v = D[p.d];
      if (running) {
        if (wait > 0) wait -= dt;
        else if (M[p.r + v[0]][p.c + v[1]] !== '#') { p.f += dt * 4; if (p.f >= 1) { p.r += v[0]; p.c += v[1]; p.f = 0; turns = 0; } }
        else {
          var key = p.r + ',' + p.c;
          if (!(key in signs)) end('🤔 A wall with no sign. The robot waits for ever.');
          else if (signs[key] === 2) end(key === '1,9' ? '🏆 Maze solved!' : '✋ It stopped, but not at the flag.');
          else if (++turns > 4) end('😵 Turning in circles.');
          else { p.d = (p.d + (signs[key] ? 1 : 3)) % 4; wait = .45; }
        }
      }
      c.clear(); M.forEach(function (r, i) { for (var j = 0; j < 11; j++) if (r[j] === '#') { g.fillStyle = k.blue; g.globalAlpha = .75; g.fillRect(j * S, i * S, S, S); g.globalAlpha = 1; } });
      text(g, '🏁', 9 * S + S / 2, S * 1.35, k.text, 18, 'center');
      Object.keys(signs).forEach(function (q) { var a = q.split(','), x = +a[1] * S + S / 2, y = +a[0] * S + S * .78; g.fillStyle = k.panel; g.fillRect(x - 24, y - 13, 48, 19); text(g, I[signs[q]] + ' ' + K[signs[q]], x, y + 1, k.text, 10, 'center'); });
      v = D[p.d]; robot(g, (p.c + v[1] * p.f) * S + S / 2, (p.r + v[0] * p.f) * S + S * .36, [0, -Math.PI / 2, Math.PI, Math.PI / 2][p.d], 24, k.gold);
    });
  };

  /* ------------------------------------------------ SLAM */
  A.slam = function (root) {
    var body = shell(root, 'Why a map needs the LiDAR', 'Left: the real room. Right: the map the robot draws. Let it drive a few laps, then switch the LiDAR correction on.');
    var W = [[10, 10, 290, 10], [290, 10, 290, 230], [290, 230, 10, 230], [10, 230, 10, 10], [100, 80, 190, 80], [190, 80, 190, 150], [190, 150, 100, 150], [100, 150, 100, 80], [10, 190, 40, 190], [40, 190, 40, 230], [250, 10, 250, 35], [250, 35, 290, 35]];
    var way = [[55, 45], [235, 60], [240, 190], [65, 180]], o = { e: 3 }, fix = false, p, q, at, dots, t, c = canvas(620, 240, 'Real room and the map'), R = reads([['e', 'Position error']]);
    function reset() { p = { x: 55, y: 110, t: 1.57 }; q = { x: 55, y: 110, t: 1.57 }; at = 0; dots = []; t = 0; } reset();
    function ray(a) { var m = 400, dx = Math.cos(a), dy = -Math.sin(a); W.forEach(function (w) { var ex = w[2] - w[0], ey = w[3] - w[1], n = dx * ey - dy * ex; if (!n) return; var s = ((w[0] - p.x) * ey - (w[1] - p.y) * ex) / n, u = ((w[0] - p.x) * dy - (w[1] - p.y) * dx) / n; if (s > 0 && u >= 0 && u <= 1) m = Math.min(m, s); }); return m; }
    var b = btn('LiDAR correction: off', function () { fix = !fix; b.textContent = 'LiDAR correction: ' + (fix ? 'on' : 'off'); if (fix) { dots = []; } });
    body.appendChild(c); body.appendChild(slider(o, 'e', 'Wheel slip', 0, 10, 1, ' %')); body.appendChild(row([b, btn('↺ Clear the map', reset, true)])); body.appendChild(R);
    loop(root, function (dt) {
      var g = c.g, k = colours(), a = way[at], want = Math.atan2(p.y - a[1], a[0] - p.x), er = wrap(want - p.t), w = clamp(3 * er, -2, 2), v = Math.abs(er) < .5 ? 45 : 5;
      if (Math.hypot(a[0] - p.x, a[1] - p.y) < 12) at = (at + 1) % 4;
      p.t += w * dt; p.x += v * Math.cos(p.t) * dt; p.y -= v * Math.sin(p.t) * dt;
      q.t += w * dt * (1 + o.e / 100); q.x += v * Math.cos(q.t) * dt * (1 + o.e / 200); q.y -= v * Math.sin(q.t) * dt * (1 + o.e / 200);
      if (fix) { q.x += (p.x - q.x) * .2; q.y += (p.y - q.y) * .2; q.t += wrap(p.t - q.t) * .2; }
      c.clear(); W.forEach(function (s) { line(g, [[s[0], s[1]], [s[2], s[3]]], k.text, 3); }); t += dt; var add = t > .15; if (add) t = 0;
      for (var i = 0; i < 48; i++) { var b2 = i * Math.PI / 24, d = ray(p.t + b2); g.globalAlpha = .25; line(g, [[p.x, p.y], [p.x + d * Math.cos(p.t + b2), p.y - d * Math.sin(p.t + b2)]], k.red, 1); g.globalAlpha = 1; if (add) dots.push([q.x + d * Math.cos(q.t + b2), q.y - d * Math.sin(q.t + b2)]); }
      if (dots.length > 14000) dots.splice(0, 48);
      g.save(); g.beginPath(); g.rect(312, 0, 308, 240); g.clip(); g.fillStyle = k.panel; g.fillRect(312, 0, 308, 240); g.fillStyle = k.text; dots.forEach(function (d) { g.fillRect(314 + d[0], d[1], 2, 2); }); robot(g, 314 + q.x, q.y, q.t, 18, k.green); g.restore(); robot(g, p.x, p.y, p.t, 18);
      var err = Math.hypot(p.x - q.x, p.y - q.y) / 40; R.put('e', err.toFixed(2) + ' m', err < .15);
    });
  };

  /* ------------------------------------------------ docking */
  A.dock = function (root) {
    var body = shell(root, 'Dock with the camera', 'The robot only knows where the sign is in its picture. Tune it until it parks straight.');
    var o = { k: .5, v: .15, l: .15 }, p, ok, old, run = false, c = canvas(640, 230, 'Robot and dock'), msg = h('p', { class: 'amr-goal', text: 'Press Dock.' }), trail = [];
    function reset() { p = { x: 1.6, y: .28, t: Math.PI - .25 }; old = []; trail = []; ok = false; } reset();
    body.appendChild(c); body.appendChild(slider(o, 'k', 'Turning gain', .1, 12, .1)); body.appendChild(slider(o, 'v', 'Speed', .05, .5, .05, ' m/s')); body.appendChild(slider(o, 'l', 'Camera delay', 0, .6, .05, ' s'));
    body.appendChild(row([btn('▶ Dock', function () { reset(); run = true; msg.textContent = 'Docking…'; })])); body.appendChild(msg);
    loop(root, function (dt) {
      var g = c.g, k = colours(), S = 340, X = function (x) { return 40 + x * S; }, Y = function (y) { return 115 - y * S; };
      if (run) {
        old.push(wrap(Math.atan2(-p.y, -p.x) - p.t)); var b = old[Math.max(0, old.length - 1 - Math.round(o.l / Math.max(dt, .008)))];
        if (Math.abs(b) > .7) { run = false; msg.textContent = '❌ The sign left the picture. Turn more gently, or drive slower.'; }
        else {
          p.t += clamp(o.k * b, -1.5, 1.5) * dt; p.x += o.v * Math.cos(p.t) * dt; p.y += o.v * Math.sin(p.t) * dt; trail.push([X(p.x), Y(p.y)]);
          if (p.x < .16) { run = false; var cm = Math.abs(p.y) * 100, dg = Math.abs(wrap(p.t - Math.PI)) * 57.3; msg.textContent = (cm < 3.1 && dg < 12 ? '✅ Docked: ' : '⚠️ Crooked: ') + cm.toFixed(1) + ' cm off, ' + dg.toFixed(0) + '° turned.'; }
        }
      }
      c.clear(); g.fillStyle = k.green; g.fillRect(X(0) - 18, Y(.1), 14, .2 * S); line(g, [[X(0), Y(0)], [X(1.7), Y(0)]], k.gold, 1, [5, 5]);
      g.globalAlpha = .15; g.fillStyle = k.blue; g.beginPath(); g.moveTo(X(p.x), Y(p.y)); g.lineTo(X(p.x + 1.5 * Math.cos(p.t + .7)), Y(p.y + 1.5 * Math.sin(p.t + .7))); g.lineTo(X(p.x + 1.5 * Math.cos(p.t - .7)), Y(p.y + 1.5 * Math.sin(p.t - .7))); g.fill(); g.globalAlpha = 1;
      if (trail.length > 1) line(g, trail, k.green, 2); robot(g, X(p.x), Y(p.y), p.t, 44);
    });
  };

  /* ------------------------------------------------ PID */
  A.pid = function (root) {
    var body = shell(root, 'Tune the motor controller', 'Gold = the speed you asked for. Green = the wheel. Press the load button: which gain brings the speed back?');
    var o = { p: 8, i: 0, f: 0 }, v = 0, sm = 0, sum = 0, load = 0, t = 0, data = [], c = canvas(640, 240, 'Wheel speed over time'), R = reads([['v', 'Wheel speed'], ['e', 'Error'], ['u', 'PWM (0 to 255)']]);
    body.appendChild(c); body.appendChild(slider(o, 'f', 'Feed-forward', 0, 20, .5)); body.appendChild(slider(o, 'p', 'P: push by the error', 0, 80, 1)); body.appendChild(slider(o, 'i', 'I: push until the error is gone', 0, 150, 5));
    body.appendChild(row([btn('🧱 Put a load on it', function () { load = load ? 0 : 45; this.textContent = load ? '🪶 Take the load off' : '🧱 Put a load on it'; })])); body.appendChild(R);
    loop(root, function (dt) {
      t += dt; var g = c.g, k = colours(), want = t % 6 < 3 ? 10 : 5, u = 0;
      for (var n = 0; n < 4; n++) { var d = dt / 4; sm += (v - sm) * Math.min(1, d / .04); var e = want - sm; sum = clamp(sum + e * d, -3, 3); u = clamp(o.f * want + o.p * e + o.i * sum, 0, 255); v += (Math.max(0, (u - 25 - load) / 11) - v) * d / .12; }
      data.push([want, v]); if (data.length > 400) data.shift(); c.clear();
      [0, 5, 10, 15].forEach(function (y) { line(g, [[34, 220 - y * 13], [634, 220 - y * 13]], k.line, 1); text(g, y, 26, 224 - y * 13, k.muted, 11, 'right'); });
      line(g, data.map(function (q, i) { return [34 + i * 1.5, 220 - q[0] * 13]; }), k.gold, 3); line(g, data.map(function (q, i) { return [34 + i * 1.5, 220 - Math.min(q[1], 16) * 13]; }), k.green, 3); text(g, 'rad/s', 40, 16, k.muted, 11);
      R.put('v', v.toFixed(1) + ' rad/s'); R.put('e', (want - v).toFixed(1), Math.abs(want - v) < .4); R.put('u', String(Math.round(u)));
    });
  };

  /* ------------------------------------------------ matching game:  <ul><li>left | right</li>…  */
  A.match = function (root) {
    var pairs = $$('li', root).map(function (l) { return l.innerHTML.split('|').map(function (s) { return s.trim(); }); }), title = root.getAttribute('data-title');
    root.innerHTML = ''; var body = shell(root, title, 'Click a card on the left, then its partner on the right.'), pick = null, left = pairs.length, miss = 0, msg = h('p', { class: 'amr-goal' });
    function mix(a) { for (var i = a.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)), t = a[i]; a[i] = a[j]; a[j] = t; } return a; }
    function col(side) {
      return h('div', {}, mix(pairs.map(function (p, i) { return [p[side], i]; })).map(function (q) {
        return h('button', { type: 'button', html: q[0], onclick: function () {
          if (this.disabled) return;
          if (!side) { if (pick) pick.b.classList.remove('on'); pick = { b: this, i: q[1] }; this.classList.add('on'); return; }
          if (!pick) return;
          if (pairs[pick.i][1] === q[0]) { pick.b.disabled = this.disabled = true; pick.b.classList.remove('on'); pick = null; left--; } else { miss++; var me = this; me.classList.add('no'); setTimeout(function () { me.classList.remove('no'); }, 400); }
          msg.textContent = left ? left + ' to go' : '🏆 All matched, ' + miss + (miss === 1 ? ' mistake.' : ' mistakes.');
        } });
      }));
    }
    body.appendChild(h('div', { class: 'amr-match' }, [col(0), col(1)])); body.appendChild(msg);
  };

  var css = '.amr-row{display:flex;flex-wrap:wrap;gap:6px;justify-content:center;margin:18px 0}.amr-row a{width:36px;height:36px;border-radius:50%;display:grid;place-items:center;font-weight:700;text-decoration:none;border:2px solid var(--border);color:var(--text);background:var(--panel)}' +
    '.amr-row a.begun{border-color:var(--gold)}.amr-row a.done{border-color:var(--accent2);background:var(--accent2);color:#fff}.amr-row a.here{outline:3px solid var(--accent);outline-offset:2px}' +
    '.amr-goal{font-weight:700;min-height:1.5em;margin:10px 0}.amr-term{background:#10151f;color:#d7e3f4;border-radius:10px;padding:12px;margin:8px 0;min-height:90px;max-height:240px;overflow:auto;white-space:pre-wrap;font:13px/1.5 ui-monospace,Consolas,monospace}' +
    '.amr-in{display:flex;gap:6px;align-items:center;font:13px ui-monospace,Consolas,monospace}.amr-in input{flex:1;min-width:0;font:inherit;padding:8px;border:1px solid var(--border);border-radius:8px;background:var(--panel2);color:var(--text)}' +
    '.amr-match{display:grid;grid-template-columns:1fr 1fr;gap:14px}.amr-match>div{display:grid;gap:6px;align-content:start}.amr-match button{font:inherit;font-size:.9em;padding:9px;border-radius:10px;border:2px solid var(--border);background:var(--panel2);color:var(--text);cursor:pointer;text-align:left}' +
    '.amr-match button.on{border-color:var(--accent)}.amr-match button.no{border-color:var(--danger)}.amr-match button:disabled{border-color:var(--accent2);opacity:.55;cursor:default}';
  document.head.appendChild(h('style', { text: css }));
  $$('[data-amr]').forEach(function (r) { var f = A[r.getAttribute('data-amr')]; if (f) f(r); });
})();
