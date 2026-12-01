// Language tabs for multi-language code examples.
//
// Authoring convention: write 2-5 CONSECUTIVE fenced code blocks in the canonical
// (alphabetical) order generic, go, java, javascript, python, ruby, typescript (any subset, no other blocks between
// them). At page load this script groups such runs into a tabbed widget. On
// print.html (and therefore in the EPUB pipeline, which renders that page) the
// blocks stay stacked in order, so every language remains visible in print.
(() => {
    const LANGS = ['generic', 'go', 'java', 'javascript', 'python', 'ruby', 'typescript'];
    const NAME = {
        python: 'Python', java: 'Java', javascript: 'JavaScript',
        go: 'Go', ruby: 'Ruby', typescript: 'TypeScript', generic: 'Generic',
    };
    const KEY = 'swebook-lang';

    // Persist ?lang= immediately — even on pages with no tab groups (front
    // page, curriculum, print.html) — so the choice carries to the next
    // chapter page a reader opens.
    const fromUrl = new URLSearchParams(window.location.search).get('lang');
    if (LANGS.includes(fromUrl)) {
        try { localStorage.setItem(KEY, fromUrl); } catch (e) { /* private mode */ }
    }

    // print.html keeps every language stacked (it feeds print and the EPUB
    // pipeline), so it stops here and ignores the selection for display.
    if (/print[^/]*\.html$/.test(window.location.pathname)) return;

    const langOf = (pre) => {
        const code = pre.querySelector(':scope > code');
        if (!code) return null;
        for (const cls of code.classList) {
            if (cls.startsWith('language-')) {
                const l = cls.slice('language-'.length);
                if (LANGS.includes(l)) return l;
            }
        }
        return null;
    };

    // Collect runs of adjacent sibling <pre> blocks with distinct known languages.
    const groups = [];
    document.querySelectorAll('main pre').forEach((pre) => {
        if (pre.dataset.tabbed) return;
        const first = langOf(pre);
        if (!first) return;
        const group = [[first, pre]];
        let el = pre.nextElementSibling;
        while (el && el.tagName === 'PRE') {
            const l = langOf(el);
            if (!l || group.some(([g]) => g === l)) break;
            group.push([l, el]);
            el = el.nextElementSibling;
        }
        group.forEach(([, p]) => { p.dataset.tabbed = '1'; });
        if (group.length >= 2) groups.push(group);
    });

    const widgets = [];
    if (!groups.length) { /* no tab groups; still add line numbers below */ }
    const select = (lang) => {
        try { localStorage.setItem(KEY, lang); } catch (e) { /* private mode */ }
        widgets.forEach(({ tabs, panes }) => {
            const has = panes.some(([l]) => l === lang);
            const show = has ? lang : panes[0][0];
            panes.forEach(([l, p]) => { p.style.display = (l === show) ? '' : 'none'; });
            tabs.forEach(([l, b]) => {
                b.classList.toggle('active', l === show);
                b.setAttribute('aria-selected', l === show ? 'true' : 'false');
                b.tabIndex = (l === show) ? 0 : -1;
            });
        });
    };

    // WAI-ARIA APG tabs pattern: tablist > tab (aria-controls, roving
    // tabindex, arrow/Home/End keys) and tabpanel (aria-labelledby,
    // tabindex=0 so keyboard users can reach a panel that has no focusable
    // content of its own before the copy button).
    groups.forEach((group, gi) => {
        const wrap = document.createElement('div');
        wrap.className = 'lang-tabs';
        const bar = document.createElement('div');
        bar.className = 'lang-tab-bar';
        group[0][1].parentNode.insertBefore(wrap, group[0][1]);
        wrap.appendChild(bar);
        bar.setAttribute('role', 'tablist');
        bar.setAttribute('aria-label', 'Example language');
        const tabs = [];
        group.forEach(([l, p]) => {
            const b = document.createElement('button');
            b.type = 'button';
            b.textContent = NAME[l] || l;
            const tabId = `lang-tab-${gi}-${l}`;
            const panelId = `lang-panel-${gi}-${l}`;
            b.id = tabId;
            b.setAttribute('role', 'tab');
            b.setAttribute('aria-controls', panelId);
            b.addEventListener('click', () => select(l));
            bar.appendChild(b);
            tabs.push([l, b]);
            p.id = panelId;
            p.setAttribute('role', 'tabpanel');
            p.setAttribute('aria-labelledby', tabId);
            p.tabIndex = 0;
            wrap.appendChild(p);
        });
        bar.addEventListener('keydown', (e) => {
            const i = tabs.findIndex(([, b]) => b === document.activeElement);
            if (i < 0) return;
            let j = null;
            if (e.key === 'ArrowRight') j = (i + 1) % tabs.length;
            else if (e.key === 'ArrowLeft') j = (i - 1 + tabs.length) % tabs.length;
            else if (e.key === 'Home') j = 0;
            else if (e.key === 'End') j = tabs.length - 1;
            if (j !== null) {
                // mdBook's document-level keydown handler turns Left/Right
                // into previous/next chapter and ignores preventDefault().
                e.preventDefault();
                e.stopPropagation();
                tabs[j][1].focus();
                select(tabs[j][0]);
            }
        });
        widgets.push({ tabs, panes: group });
    });

    let saved = null;
    try { saved = localStorage.getItem(KEY); } catch (e) { /* private mode */ }
    select(LANGS.includes(fromUrl) ? fromUrl : (LANGS.includes(saved) ? saved : 'ruby'));


// Line-number gutters for every fenced code block (not mermaid diagrams).
// The gutter is a sibling of <code>, so copy buttons and text selection of
// the code itself stay clean. print.html is excluded by the guard above,
// which also keeps the EPUB pipeline free of number columns.

// Syntax highlighting for the `generic` (pseudocode) tab. mdBook's highlight.js
// has no pseudocode grammar, so we tokenize our small, fixed pseudocode
// vocabulary ourselves and emit the SAME hljs-* classes the other languages
// use — the Radical (dark) and One Light (light) palettes then color it for
// free. Runs on `load`, after highlight.js has processed the page (the EPUB
// gets its own highlighting from a skylighting definition, not this).
const G_KW = new Set(['function', 'end', 'return', 'if', 'then', 'else', 'for',
    'each', 'in', 'while', 'do', 'raise', 'new', 'step', 'repeat', 'until',
    'break', 'continue', 'and', 'or', 'not', 'is', 'to', 'with', 'of']);
const G_LIT = new Set(['true', 'false', 'nil', 'null', 'nothing', 'none', 'empty', 'missing']);
const G_BI = new Set(['print', 'assert', 'append', 'sort', 'length', 'count']);
const gEsc = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
const G_RE = /(\/\/[^\n]*)|("(?:[^"\\]|\\.)*")|(\b\d+(?:\.\d+)?\b)|(<-|<=|>=|!=|[-+*/=<>])|([A-Za-z_]\w*)/g;
const highlightGeneric = (code) => {
    const src = code.textContent;
    let out = '', last = 0, m, prev = null;
    while ((m = G_RE.exec(src))) {
        out += gEsc(src.slice(last, m.index));
        last = G_RE.lastIndex;
        if (m[1]) { out += `<span class="hljs-comment">${gEsc(m[1])}</span>`; prev = null; }
        else if (m[2]) { out += `<span class="hljs-string">${gEsc(m[2])}</span>`; prev = null; }
        else if (m[3]) { out += `<span class="hljs-number">${gEsc(m[3])}</span>`; prev = null; }
        else if (m[4]) { out += `<span class="hljs-operator">${gEsc(m[4])}</span>`; prev = null; }
        else {
            const w = m[5], lw = w.toLowerCase();
            const cls = G_KW.has(lw) ? 'hljs-keyword' : G_LIT.has(lw) ? 'hljs-literal'
                : G_BI.has(lw) ? 'hljs-built_in' : (prev === 'function' ? 'hljs-title function_' : null);
            out += cls ? `<span class="${cls}">${gEsc(w)}</span>` : gEsc(w);
            prev = lw;
        }
    }
    out += gEsc(src.slice(last));
    code.innerHTML = out;
    code.classList.add('hljs');
};
window.addEventListener('load', () => {
    document.querySelectorAll('main pre > code.language-generic').forEach(highlightGeneric);
});

document.querySelectorAll('main pre:not(.mermaid) > code').forEach((code) => {
    const pre = code.parentElement;
    if (pre.querySelector('.code-ln')) return;
    const text = code.textContent.replace(/\n$/, '');
    const n = text.split('\n').length;
    const gutter = document.createElement('span');
    gutter.className = 'code-ln';
    gutter.setAttribute('aria-hidden', 'true');
    gutter.textContent = Array.from({ length: n }, (_, i) => i + 1).join('\n');
    pre.insertBefore(gutter, code);
    pre.classList.add('has-ln');
});

})();
