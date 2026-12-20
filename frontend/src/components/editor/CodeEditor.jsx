import { useRef, useEffect, useState } from "react";
import Editor from "@monaco-editor/react";

// keys must match backend/services/judge0.service.js LANGUAGE_IDS
export const LANGUAGES = [
  { value: "c", label: "C", monaco: "c" },
  { value: "cpp", label: "C++", monaco: "cpp" },
  { value: "java", label: "Java", monaco: "java" },
  { value: "python", label: "Python", monaco: "python" },
  { value: "csharp", label: "C#", monaco: "csharp" },
  { value: "go", label: "Go", monaco: "go" },
  { value: "rust", label: "Rust", monaco: "rust" },
  { value: "swift", label: "Swift", monaco: "swift" },
  { value: "javascript", label: "JavaScript", monaco: "javascript" },
  { value: "php", label: "PHP", monaco: "php" },
  { value: "kotlin", label: "Kotlin", monaco: "kotlin" },
  { value: "ruby", label: "Ruby", monaco: "ruby" },
  { value: "scala", label: "Scala", monaco: "scala" },
];

// Hello World starter snippets for every supported language.
// Shown automatically when the user selects a language.
// Dismissed (editor cleared) when the user presses any key except Tab.
export const HELLO_WORLD = {
  c:          '#include <stdio.h>\nint main() {\n    printf("Hello, World!\\n");\n    return 0;\n}\n',
  cpp:        '#include <iostream>\nint main() {\n    std::cout << "Hello, World!" << std::endl;\n    return 0;\n}\n',
  java:       'public class Main {\n    public static void main(String[] args) {\n        System.out.println("Hello, World!");\n    }\n}\n',
  python:     'print("Hello, World!")\n',
  csharp:     'using System;\nclass Program {\n    static void Main() {\n        Console.WriteLine("Hello, World!");\n    }\n}\n',
  go:         'package main\nimport "fmt"\nfunc main() {\n    fmt.Println("Hello, World!")\n}\n',
  rust:       'fn main() {\n    println!("Hello, World!");\n}\n',
  swift:      'print("Hello, World!")\n',
  javascript: 'console.log("Hello, World!");\n',
  php:        '<?php\necho "Hello, World!";\n',
  kotlin:     'fun main() {\n    println("Hello, World!")\n}\n',
  ruby:       'puts "Hello, World!"\n',
  scala:      'object Main extends App {\n  println("Hello, World!")\n}\n',
};

const CodeEditor = ({
  language,
  onLanguageChange,
  code,
  onCodeChange,
  stdin,
  onStdinChange,
  onRun,
  running,
  isTutorial,        // true when the current editor content is a tutorial snippet
  onDismissTutorial, // callback to clear the tutorial (empties editor, lets user type freely)
  stdinOpen,         // mobile: whether the stdin drawer is expanded (controlled by parent)
  onStdinToggle,     // mobile: toggle callback from parent
}) => {
  const monacoLang = LANGUAGES.find((l) => l.value === language)?.monaco || "plaintext";

  // Use refs to keep event handlers inside Monaco's onMount from capturing stale closure values.
  // Without this, isTutorial / tabPressed would always read the initial value regardless of state.
  const isTutorialRef = useRef(isTutorial);
  useEffect(() => { isTutorialRef.current = isTutorial; }, [isTutorial]);

  const onDismissRef = useRef(onDismissTutorial);
  useEffect(() => { onDismissRef.current = onDismissTutorial; }, [onDismissTutorial]);

  // Tracks whether the user has pressed Tab at least once while the snippet is shown.
  // Once Tab is pressed the snippet is "accepted" — no further key press will dismiss it.
  // Resets to false each time a fresh snippet loads (isTutorial flips back to true).
  const tabPressedRef = useRef(false);
  // tabAccepted mirrors tabPressedRef as React state so the component re-renders
  // and the opacity transition fires when Tab is first pressed.
  const [tabAccepted, setTabAccepted] = useState(false);
  // Stable ref to setTabAccepted so the Monaco closure can call it without going stale.
  const setTabAcceptedRef = useRef(setTabAccepted);

  // Reset tab flags whenever isTutorial becomes true (e.g. first load).
  useEffect(() => {
    if (isTutorial) {
      tabPressedRef.current = false;
      setTabAccepted(false);
    }
  }, [isTutorial]);

  // Reset tab flags on every language change.
  // This is necessary because if isTutorial is already true when the language switches,
  // the isTutorial effect above won't fire (the value didn't change).
  useEffect(() => {
    tabPressedRef.current = false;
    setTabAccepted(false);
  }, [language]);

  const handleEditorDidMount = (editor, monaco) => {
    // Remeasure fonts after web fonts load so Monaco renders correctly
    if (document.fonts) {
      document.fonts.ready.then(() => {
        monaco.editor.remeasureFonts();
      });
    }

    // Dismiss logic:
    //  - Tab pressed first  → mark snippet as accepted; never dismiss on subsequent keys.
    //  - Any other key first → dismiss immediately (clear the snippet).
    // Mouse clicks never dismiss the snippet.
    editor.onKeyDown((e) => {
      if (!isTutorialRef.current) return;

      if (e.keyCode === monaco.KeyCode.Tab) {
        // User pressed Tab — accept the snippet; lock it in permanently.
        tabPressedRef.current = true;
        setTabAcceptedRef.current(true); // triggers re-render → opacity 1
      } else if (!tabPressedRef.current) {
        // Non-Tab key before any Tab — dismiss the snippet.
        onDismissRef.current?.();
      }
      // If tabPressedRef.current is already true, do nothing — snippet stays.
    });
  };

  return (
    <div
      className="card fade-in"
      style={{ display: "flex", flexDirection: "column", height: "100%", overflow: "hidden" }}
    >
      {/* ── Toolbar (hidden on mobile — parent renders a sticky toolbar instead) ── */}
      <div
        className="editor-card-toolbar"
        style={{
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          padding: "0.75rem 1rem",
          borderBottom: "1px solid var(--border)",
        }}
      >
        <select
          className="input"
          style={{ width: "auto" }}
          value={language}
          onChange={(e) => onLanguageChange(e.target.value)}
        >
          {LANGUAGES.map((l) => (
            <option key={l.value} value={l.value}>
              {l.label}
            </option>
          ))}
        </select>
        <button className="btn btn-primary" onClick={onRun} disabled={running}>
          {running ? "Running…" : "Run"}
        </button>
      </div>

      {/* ── Monaco editor ── */}
      <div
        style={{
          flex: 1,
          minHeight: 0,
          opacity: isTutorial && !tabAccepted ? 0.35 : 1,
          transition: "opacity 0.3s ease",
        }}
      >
        <Editor
          language={monacoLang}
          value={code}
          onChange={(value) => onCodeChange(value ?? "")}
          onMount={handleEditorDidMount}
          theme="vs"
          options={{
            fontSize: 14,
            minimap: { enabled: false },
            fontFamily: "'JetBrains Mono', 'Fira Code', Consolas, 'Courier New', monospace",
          }}
        />
      </div>

      {/* ── stdin: toggle button (mobile) / always-visible (desktop) ── */}
      <button className="stdin-toggle" onClick={onStdinToggle}>
        {stdinOpen ? "▾ stdin" : "▸ stdin (optional)"}
      </button>

      {/* On desktop the textarea is always shown; on mobile it obeys stdinOpen */}
      <textarea
        className="input mono"
        placeholder="stdin (optional)"
        value={stdin}
        onChange={(e) => onStdinChange(e.target.value)}
        rows={3}
        style={{
          borderRadius: 0,
          borderLeft: "none",
          borderRight: "none",
          borderBottom: "none",
          resize: "vertical",
          // On desktop stdinOpen is undefined → always show.
          // On mobile it is a boolean controlled by the parent toggle.
          display: stdinOpen == null || stdinOpen ? "block" : "none",
        }}
      />
    </div>
  );
};

export default CodeEditor;
