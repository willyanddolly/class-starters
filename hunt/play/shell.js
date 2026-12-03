// The play terminal's shell: a small pretend terminal for the treasure hunt, in the browser.
// It knows a few commands, works on a pretend folder tree held in memory (made from class-starters/hunt by build_tree.py),
// and never touches the player's computer or the network. tests/w1.py checks its answers against a real bash, line by line.
//
//   var sh = PlayShell.create(tree, {cwd: "start-here"});
//   sh.run("ls")   -> ["README.txt  attic  garden  kitchen  note.txt  pencil-cup"]
//
// Paths inside are relative to the home folder ("~"); the hunt lives at ~/class-starters/hunt, the way the class shows it.
(function (root) {
  "use strict";
  var HUNT = "class-starters/hunt";
  // small on purpose: a practice terminal keeps commands, answers, pipes and files short, and says so kindly
  var MAX_LINE = 512, MAX_OUT = 500, MAX_PIPE = 8, MAX_ENTRIES = 300, MAX_FILE = 65536;
  var KNOWN = ["pwd", "ls", "cd", "cat", "head", "tail", "wc", "grep", "find", "mv", "mkdir", "echo", "sh", "clear", "help"];

  function create(tree, opts) {
    // no prototype: a room or file called __proto__, constructor or toString is just a name (W1 tests it)
    var fs = Object.create(null);
    var original = Object.create(null);
    fs[""] = null;
    fs["class-starters"] = null;
    fs[HUNT] = null;
    Object.keys(tree).forEach(function (k) {
      fs[HUNT + "/" + k] = tree[k];
      original[HUNT + "/" + k] = tree[k];
    });
    var cwd = norm(HUNT + "/" + ((opts && opts.cwd) || ""));
    // the room names the last ls printed, so the page can color them the way real terminals color folders
    var lsRooms = [];

    // ---- paths ----
    function norm(p) {
      var out = [];
      p.split("/").forEach(function (part) {
        if (part === "" || part === ".") return;
        if (part === "..") out.pop();
        else out.push(part);
      });
      return out.join("/");
    }
    function resolve(p) {
      if (p === "~" || p.indexOf("~/") === 0) return norm(p.slice(1));
      if (p.charAt(0) === "/") return norm(p);
      return norm(cwd + "/" + p);
    }
    function isDir(p) { return Object.prototype.hasOwnProperty.call(fs, p) && fs[p] === null; }
    function isFile(p) { return Object.prototype.hasOwnProperty.call(fs, p) && typeof fs[p] === "string"; }
    function exists(p) { return Object.prototype.hasOwnProperty.call(fs, p); }
    function parent(p) { var i = p.lastIndexOf("/"); return i < 0 ? "" : p.slice(0, i); }
    function base(p) { var i = p.lastIndexOf("/"); return p.slice(i + 1); }
    function children(d) {
      var pre = d === "" ? "" : d + "/";
      return Object.keys(fs).filter(function (k) {
        return k !== d && k.indexOf(pre) === 0 && k.slice(pre.length).indexOf("/") < 0;
      }).map(base).sort(byC);
    }
    function below(d) {
      var pre = d === "" ? "" : d + "/";
      return Object.keys(fs).filter(function (k) { return k.indexOf(pre) === 0 && k !== d; });
    }
    function byC(a, b) { return a < b ? -1 : a > b ? 1 : 0; }
    function shown(p) {
      return p === "" ? "~" : "~/" + p;
    }
    function lines(text) {
      if (text === "") return [];
      var l = text.split("\n");
      if (l[l.length - 1] === "") l.pop();
      return l;
    }

    // ---- reading the command line ----
    function words(s) {
      var out = [], cur = "", q = null, any = false;
      for (var i = 0; i < s.length; i++) {
        var c = s.charAt(i);
        if (q) {
          if (c === q) q = null; else cur += c;
        } else if (c === '"' || c === "'") {
          q = c; any = true;
        } else if (c === " " || c === "\t") {
          if (cur !== "" || any) { out.push(cur); cur = ""; any = false; }
        } else {
          cur += c;
        }
      }
      if (cur !== "" || any) out.push(cur);
      return out;
    }
    function splitPipes(s) {
      var parts = [], cur = "", q = null;
      for (var i = 0; i < s.length; i++) {
        var c = s.charAt(i);
        if (q) { if (c === q) q = null; cur += c; }
        else if (c === '"' || c === "'") { q = c; cur += c; }
        else if (c === "|") { parts.push(cur); cur = ""; }
        else cur += c;
      }
      parts.push(cur);
      return parts;
    }
    function numFlag(args, dflt) {
      var n = dflt, rest = [];
      for (var i = 0; i < args.length; i++) {
        var a = args[i];
        if (a === "-n" && i + 1 < args.length) { n = parseInt(args[++i], 10); }
        else if (/^-\d+$/.test(a)) { n = parseInt(a.slice(1), 10); }
        else rest.push(a);
      }
      return { n: n, rest: rest };
    }
    // * and ? the way find -name reads them, matched step by step (no RegExp is ever built from what was typed)
    function globMatch(pat, name) {
      var p = 0, n = 0, star = -1, mark = 0;
      while (n < name.length) {
        if (p < pat.length && (pat.charAt(p) === "?" || pat.charAt(p) === name.charAt(n))) { p++; n++; }
        else if (p < pat.length && pat.charAt(p) === "*") { star = p++; mark = n; }
        else if (star >= 0) { p = star + 1; n = ++mark; }
        else return false;
      }
      while (p < pat.length && pat.charAt(p) === "*") p++;
      return p === pat.length;
    }
    function echoes(script) {
      var out = [], m, re = /echo "([^"]*)"/g;
      while ((m = re.exec(script)) !== null) out.push(m[1]);
      return out;
    }
    function setting(script, name) {
      var found = "";
      script.split("\n").forEach(function (l) {
        var head = name + '="';
        if (!found && l.indexOf(head) === 0 && l.lastIndexOf('"') > head.length - 1) found = l.slice(head.length, l.lastIndexOf('"'));
      });
      return found;
    }
    function full() { return Object.keys(fs).length >= MAX_ENTRIES; }

    // ---- the commands; each takes (args, stdin lines or null) and returns output lines ----
    function readFiles(cmd, args, stdin, open) {
      if (!args.length) return { text: stdin || [], err: [] };
      var text = [], err = [];
      args.forEach(function (a) {
        var p = resolve(a);
        if (isDir(p)) err.push(cmd + ": " + a + ": Is a directory");
        else if (!isFile(p)) err.push(open ? cmd + ": cannot open '" + a + "' for reading: No such file or directory" : cmd + ": " + a + ": No such file or directory");
        else text = text.concat(lines(fs[p]));
      });
      return { text: text, err: err };
    }

    var cmds = {
      pwd: function () { return [shown(cwd)]; },
      cd: function (args) {
        var a = args[0];
        var p = (a === undefined || a === "~") ? "" : resolve(a);
        if (!exists(p)) return ["bash: cd: " + a + ": No such file or directory"];
        if (!isDir(p)) return ["bash: cd: " + a + ": Not a directory"];
        cwd = p;
        return [];
      },
      ls: function (args) {
        var targets = args.filter(function (a) { return a.charAt(0) !== "-"; });
        if (!targets.length) {
          lsRooms = children(cwd).filter(function (n) { return isDir(norm(cwd + "/" + n)); });
          return [children(cwd).join("  ")].filter(Boolean);
        }
        var out = [];
        targets.forEach(function (a) {
          var p = resolve(a);
          if (!exists(p)) out.push("ls: cannot access '" + a + "': No such file or directory");
          else if (isFile(p)) out.push(a);
          else {
            lsRooms = lsRooms.concat(children(p).filter(function (n) { return isDir(norm(p + "/" + n)); }));
            if (targets.length > 1) out.push(a + ":");
            var c = children(p).join("  ");
            if (c) out.push(c);
          }
        });
        return out;
      },
      cat: function (args, stdin) {
        var r = readFiles("cat", args, stdin, false);
        return r.text.concat(r.err);
      },
      head: function (args, stdin) {
        var f = numFlag(args, 10);
        var r = readFiles("head", f.rest, stdin, true);
        return r.text.slice(0, f.n).concat(r.err);
      },
      tail: function (args, stdin) {
        var f = numFlag(args, 10);
        var r = readFiles("tail", f.rest, stdin, true);
        return (f.n ? r.text.slice(-f.n) : []).concat(r.err);
      },
      wc: function (args, stdin) {
        var flags = args.filter(function (a) { return a.charAt(0) === "-"; }).join("");
        var files = args.filter(function (a) { return a.charAt(0) !== "-"; });
        function count(text, name) {
          var raw = text === null ? "" : text;
          var l = (raw.match(/\n/g) || []).length;
          var w = raw.split(/\s+/).filter(Boolean).length;
          var c = typeof TextEncoder !== "undefined" ? new TextEncoder().encode(raw).length : unescape(encodeURIComponent(raw)).length;
          var parts = [];
          if (!flags || flags.indexOf("l") >= 0) parts.push(l);
          if (!flags || flags.indexOf("w") >= 0) parts.push(w);
          if (!flags || flags.indexOf("c") >= 0) parts.push(c);
          return parts.join(" ") + (name ? " " + name : "");
        }
        if (!files.length) return [count(stdin && stdin.length ? stdin.join("\n") + "\n" : "", "")];
        return files.map(function (a) {
          var p = resolve(a);
          if (isDir(p)) return "wc: " + a + ": Is a directory";
          if (!isFile(p)) return "wc: " + a + ": No such file or directory";
          return count(fs[p], a);
        });
      },
      grep: function (args, stdin) {
        var ci = false, num = false, rest = [];
        args.forEach(function (a) {
          if (/^-[in]+$/.test(a)) { if (a.indexOf("i") >= 0) ci = true; if (a.indexOf("n") >= 0) num = true; }
          else rest.push(a);
        });
        var pat = rest.shift();
        if (pat === undefined) return ["Usage: grep [OPTION]... PATTERNS [FILE]..."];
        var needle = ci ? pat.toLowerCase() : pat;
        function match(text, name) {
          var out = [];
          text.forEach(function (l, i) {
            if ((ci ? l.toLowerCase() : l).indexOf(needle) >= 0) out.push((name ? name + ":" : "") + (num ? (i + 1) + ":" : "") + l);
          });
          return out;
        }
        if (!rest.length) return match(stdin || [], "");
        var out = [];
        rest.forEach(function (a) {
          var p = resolve(a);
          if (isDir(p)) out.push("grep: " + a + ": Is a directory");
          else if (!isFile(p)) out.push("grep: " + a + ": No such file or directory");
          else out = out.concat(match(lines(fs[p]), rest.length > 1 ? a : ""));
        });
        return out;
      },
      find: function (args) {
        var start = ".", name = null;
        for (var i = 0; i < args.length; i++) {
          if (args[i] === "-name") name = args[++i];
          else start = args[i];
        }
        var p = resolve(start);
        if (!exists(p)) return ["find: '" + start + "': No such file or directory"];
        var all = [p].concat(isDir(p) ? below(p) : []);
        var startName = start.replace(/\/+$/, "").split("/").pop() || start;
        return all.filter(function (k) { return name === null || globMatch(name, k === p ? startName : base(k)); }).map(function (k) {
          var tail = k === p ? "" : k.slice(p === "" ? 0 : p.length + 1);
          return tail ? (start.replace(/\/$/, "") + "/" + tail) : start;
        }).sort(byC);
      },
      mv: function (args) {
        if (args.length !== 2) return ["mv: missing file operand"];
        var src = resolve(args[0]), dst = resolve(args[1]);
        if (!exists(src)) return ["mv: cannot stat '" + args[0] + "': No such file or directory"];
        if (isDir(dst)) dst = norm(dst + "/" + base(src));
        else if (/\/$/.test(args[1]) && isDir(parent(dst))) return ["mv: cannot move '" + args[0] + "' to '" + args[1] + "': Not a directory"];
        else if (!isDir(parent(dst))) return ["mv: cannot move '" + args[0] + "' to '" + args[1] + "': No such file or directory"];
        if (dst === src) return [];
        below(src).concat([src]).forEach(function (k) {
          var nk = dst + k.slice(src.length);
          fs[nk] = fs[k];
          delete fs[k];
        });
        return [];
      },
      mkdir: function (args) {
        var out = [];
        args.filter(function (a) { return a.charAt(0) !== "-"; }).forEach(function (a) {
          var p = resolve(a);
          if (exists(p)) out.push("mkdir: cannot create directory ‘" + a + "’: File exists");
          else if (!isDir(parent(p))) out.push("mkdir: cannot create directory ‘" + a + "’: No such file or directory");
          else if (full()) out.push("This practice terminal keeps the hunt small: 300 rooms and files at most.");
          else fs[p] = null;
        });
        return out;
      },
      echo: function (args) { return [args.join(" ")]; },
      sh: function (args) {
        var a = args[0];
        if (a === undefined) return ["This practice terminal runs only the hunt's own scripts: sh check.sh or sh reset.sh"];
        var p = resolve(a);
        if (!isFile(p)) return ["sh: " + a + ": No such file or directory"];
        var dir = parent(p), say = echoes(fs[p]);
        if (p === HUNT + "/check.sh") {
          if (isFile(HUNT + "/start-here/pencil-cup/pencil.txt")) return [say[1]];
          if (!isDir(HUNT + "/start-here")) return [say[2]];
          // the same order as the kit's check.sh: a wrong name in the cup, then a pencil that has left its box, then not found yet
          var cup = HUNT + "/start-here/pencil-cup";
          if (isDir(cup) && children(cup).some(function (n) { return n !== "README.txt" && isFile(cup + "/" + n); })) return say.slice(3, 5);
          if (!isFile(HUNT + "/start-here/attic/box-crayon/pencil.txt")) return say.slice(5, 7);
          return say.slice(7, 9);
        }
        if (p === HUNT + "/reset.sh") {
          below(HUNT + "/start-here").concat([HUNT + "/start-here"]).forEach(function (k) { delete fs[k]; });
          Object.keys(original).forEach(function (k) {
            if (k === HUNT + "/start-here" || k.indexOf(HUNT + "/start-here/") === 0) fs[k] = original[k];
          });
          return [say[say.length - 1]];
        }
        if (base(p) === "check.sh" && /TREASURE=/.test(fs[p])) {
          var t = setting(fs[p], "TREASURE"), g = setting(fs[p], "GOAL");
          var fill = function (s) { return s.split("$TREASURE").join(t).split("$GOAL").join(g); };
          var goal = norm(dir + "/" + g);
          if (!isDir(goal)) return [fill(say[0])];
          if (isFile(goal + "/" + t)) return [fill(say[1])];
          var hidden = below(goal).some(function (k) { return base(k) === t; });
          return [fill(hidden ? say[3] : say[2])];
        }
        return ["This practice terminal runs only the hunt's own scripts. Try " + a + " in a real terminal, after you've read it."];
      },
      help: function () {
        return ["This is a practice terminal. It knows:",
                "  pwd                  where you are",
                "  ls  or  ls ROOM      what's in a room",
                "  cd ROOM              walk into a room;  cd ..  goes up one",
                "  cat FILE             what's in a file",
                "  head -3 FILE         the first 3 lines  (tail: the last)",
                "  wc -l FILE           count the lines",
                "  grep WORD FILE       every line with that word  (-i: any case, -n: line numbers)",
                "  find . -name NAME    look in this room and every room inside it",
                "  mv FILE ROOM/        move a file into a room  (the / means into)",
                "  mkdir ROOM           make a room",
                "  echo WORDS > FILE    write a file",
                "  sh check.sh          run the hunt's check",
                "  A | B                hand A's answer to B",
                "  clear                a clean screen",
                "The real terminal on your computer knows much more."];
      },
      clear: function () { return []; }
    };

    function runOne(seg, stdin) {
      var redirect = null;
      var m = /^(.*?)\s>\s*(\S+)\s*$/.exec(seg);
      if (m) { seg = m[1]; redirect = m[2]; }
      var w = words(seg);
      if (!w.length) return [];
      var name = w[0], args = w.slice(1);
      if (!Object.prototype.hasOwnProperty.call(cmds, name)) {
        return ["This practice terminal doesn't know `" + name + "` yet. Try it in a real terminal. (Type help for the ones it knows.)"];
      }
      var out = cmds[name](args, stdin);
      if (redirect !== null) {
        var p = resolve(redirect);
        if (isDir(p)) return ["bash: " + redirect + ": Is a directory"];
        if (!isDir(parent(p))) return ["bash: " + redirect + ": No such file or directory"];
        var text = out.length ? out.join("\n") + "\n" : "";
        if (text.length > MAX_FILE) return ["This practice terminal keeps files short: 64 KB at most."];
        if (!exists(p) && full()) return ["This practice terminal keeps the hunt small: 300 rooms and files at most."];
        fs[p] = text;
        return [];
      }
      return out;
    }

    function run(line) {
      lsRooms = [];
      if (line.length > MAX_LINE) return ["This practice terminal keeps commands short: 512 characters at most."];
      var segs = splitPipes(line.trim());
      if (segs.length > MAX_PIPE) return ["This practice terminal keeps pipes short: 8 commands at most."];
      var out = null;
      for (var i = 0; i < segs.length; i++) out = runOne(segs[i].trim(), out);
      out = out || [];
      if (out.length > MAX_OUT) out = out.slice(0, MAX_OUT).concat(["(cut short: this practice terminal shows 500 lines at most)"]);
      return out;
    }

    return {
      run: run,
      // the same lines, each with the room names to color when the line came straight from ls (not piped, not redirected)
      runRich: function (line) {
        var out = run(line);
        var last = splitPipes(line.trim()).pop().trim();
        var fromLs = /^ls(\s|$)/.test(last) && !/>/.test(last);
        return out.map(function (t) { return { text: t, rooms: fromLs ? lsRooms.slice() : [] }; });
      },
      cwd: function () { return shown(cwd); },
      // for Tab: the names in a room (relative to where you are), each marked room or file; reads only, changes nothing
      names: function (dir) {
        var p = resolve(dir || ".");
        if (!isDir(p)) return [];
        return children(p).map(function (n) { return { name: n, room: isDir(norm(p + "/" + n)) }; });
      },
      known: KNOWN.slice()
    };
  }

  var api = { create: create };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.PlayShell = api;
})(this);
