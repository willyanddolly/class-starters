// The play terminal's page: wires shell.js to the input and the output on /play/hunt/.
// No network, no storage: the hunt lives in this page's memory, and a reload starts it fresh (so does sh reset.sh).
(function () {
  "use strict";
  var sh = PlayShell.create(window.HUNT_TREE, { cwd: "" });
  var out = document.getElementById("out");
  var cmd = document.getElementById("cmd");
  var prompt = document.getElementById("prompt");
  var history = [], back = 0;
  var MAX_LINE = 512, MAX_ROWS = 500, MAX_HISTORY = 100;

  function say(text, cls, rooms) {
    var p = document.createElement("div");
    if (cls) p.className = cls;
    if (rooms && rooms.length) {
      // rooms in color, the way real terminals color folders; built from text nodes and spans, never from HTML
      text.split("  ").forEach(function (name, i) {
        if (i) p.appendChild(document.createTextNode("  "));
        if (rooms.indexOf(name) >= 0) {
          var s = document.createElement("span");
          s.className = "room";
          s.textContent = name;
          p.appendChild(s);
        } else {
          p.appendChild(document.createTextNode(name));
        }
      });
    } else {
      p.textContent = text;
    }
    out.appendChild(p);
    while (out.childElementCount > MAX_ROWS) out.removeChild(out.firstChild);
  }
  function showPrompt() { prompt.textContent = sh.cwd() + " $"; }

  function run(line) {
    say(sh.cwd() + " $ " + line, "typed");
    if (line.trim() === "clear") {
      out.textContent = "";
    } else if (line.trim() !== "") {
      sh.runRich(line).forEach(function (l) { say(l.text, "", l.rooms); });
    }
    if (line.trim() !== "" && history[history.length - 1] !== line) history.push(line);
    if (history.length > MAX_HISTORY) history.splice(0, history.length - MAX_HISTORY);
    back = history.length;
    showPrompt();
    out.scrollTop = out.scrollHeight;
    cmd.scrollIntoView({ block: "nearest" });
  }

  // Tab finishes the last word with a room or file name from the pretend folders, like a real terminal does
  function complete() {
    var v = cmd.value, i = v.lastIndexOf(" ") + 1;
    var word = v.slice(i), j = word.lastIndexOf("/") + 1;
    var dir = word.slice(0, j), start = word.slice(j);
    var names = sh.names(dir).filter(function (n) { return n.name.indexOf(start) === 0; });
    if (names.length === 1) {
      cmd.value = v.slice(0, i) + dir + names[0].name + (names[0].room ? "/" : " ");
    }
  }

  cmd.addEventListener("keydown", function (e) {
    if (e.key === "Enter") {
      e.preventDefault();
      var line = cmd.value;
      cmd.value = "";
      run(line);
    } else if (e.key === "ArrowUp") {
      if (back > 0) { back--; cmd.value = history[back]; }
      e.preventDefault();
    } else if (e.key === "ArrowDown") {
      if (back < history.length - 1) { back++; cmd.value = history[back]; } else { back = history.length; cmd.value = ""; }
      e.preventDefault();
    } else if (e.key === "Tab" && !e.shiftKey) {
      e.preventDefault();
      complete();
    }
  });
  // a paste keeps its first line only, without control, zero-width or direction-flipping characters, and never runs by itself
  cmd.addEventListener("paste", function (e) {
    var data = (e.clipboardData || window.clipboardData);
    if (!data) return;
    e.preventDefault();
    var text = data.getData("text/plain") || data.getData("Text") || "";
    text = text.split(/\r\n|\r|\n|\u2028|\u2029/)[0].replace(/[\u0000-\u001f\u007f-\u009f\u200b-\u200f\u202a-\u202e\u2060-\u2069\ufeff]/g, "");
    var a = cmd.selectionStart || 0, b = cmd.selectionEnd || 0;
    var v = (cmd.value.slice(0, a) + text + cmd.value.slice(b)).slice(0, MAX_LINE);
    cmd.value = v;
    var at = Math.min(a + text.length, v.length);
    cmd.setSelectionRange(at, at);
  });
  cmd.addEventListener("input", function () {
    if (cmd.value.length > MAX_LINE) cmd.value = cmd.value.slice(0, MAX_LINE);
  });
  out.addEventListener("click", function () {
    if (!window.getSelection || String(window.getSelection()) === "") cmd.focus();
  });

  say("This is a practice terminal for the treasure hunt. It knows a few commands; type help to see them.", "intro");
  say("You're in the hunt folder. To start, type:  cd start-here", "intro");
  showPrompt();
  cmd.focus();
})();
