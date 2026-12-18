// Suggestions only. Context is limited to the current draft and selected task type.
function predictIntent(text, kind) {
  const hint = {
    code: 'Review code',
    troubleshoot: 'Diagnose a failure',
    documents: 'Review documentation',
    search: 'Locate evidence'
  }[kind];
  const task = text.split('\n').find(line => !/^Context: /i.test(line) && line.trim());
  if (!task) return '';
  if (/^(?:continue|proceed|do it|fix it|same again)\b/i.test(task)) {
    return (hint || 'Follow up') + ' · Name the target and desired outcome.';
  }
  // Do not turn a prohibition into the likely goal.
  const positive = task.split(/\b(?:do not|don't|never|without|avoid|must not|cannot)\b/i)[0];
  if (!positive.trim()) return 'Constraint detected · Specify the permitted task.';
  const actions = [
    [/\b(?:compare|contrast|differences? between|differ|diff)\b/i, 'Compare alternatives'],
    [/\b(?:debug|diagnose|root cause|why (?:is|does|did)|troubleshoot)\b/i, 'Diagnose a failure'],
    [/\b(?:find|locate|where|look for|pinpoint)\b/i, 'Locate evidence'],
    [/\b(?:explain|describe|walk me through)\b/i, 'Explain behavior'],
    [/\b(?:review|audit|assess)\b/i, 'Review changes'],
    [/\b(?:summarize|summary of)\b/i, 'Summarize'],
    [/\b(?:implement|fix|build|create)\b/i, 'Propose changes']
  ];
  // Prefer the leading action over nouns like “diff” later in a review request.
  const clause = positive.replace(/^create a summary of /i, 'summarize ');
  let action, first = Infinity;
  for (const [pattern, label] of actions) {
    const position = clause.search(pattern);
    if (position >= 0 && position < first) {
      action = label;
      first = position;
    }
  }
  if (!action) return hint ? hint + ' · Based on task type only.' : '';
  return hint && hint !== action ? action + ' · ' + hint : action;
}

function optimizeRequest(text) {
  // Treat code, literal data, and instructions about wording or multiplicity as opaque.
  if (text.length > 16384 || /[\r\u2028\u2029`{}<>"]|\b(?:verbatim|literal|exact wording|unchanged|repeat\w*|duplicate\w*|occurrences?|frequency|count|how many|twice|order|sequence|most recent|last|latest|timeline|events?|logs?|votes?|each line|this (?:message|prompt|sentence))\b/i.test(text)) return text;
  const lines = text.split('\n');
  const task = lines.shift();
  // Only deduplicate explicitly labelled prose facts. Never fold logs, code,
  // free-form paragraphs, or near matches differing in numbers, case or polarity.
  if (!task || !lines.every(line => /^Context: [a-zA-Z0-9][a-zA-Z0-9 .,%-]{2,240}$/.test(line))) return text;
  const facts = [...new Set(lines)];
  let short = task;
  if (!task.trimEnd().endsWith('?')) {
    short = task.replace(/^(?:(?:hi|hello|hey)[,!] +)?(?:i (?:would like|need|want) you to |i was wondering if you could |(?:could|can|would) you (?:please )?|please )(?=(?:find|trace|compare|explain|identify|review|assess|list|summarize|show|check|locate|describe|calculate|return|give|write|create|build|fix|test|analyze|provide|determine|tell) +)/i, '');
    // Whole leading constructions only. Leave the object and qualifications intact.
    const phrases = [
      [/^(?:give me|provide(?: me with)?) a summary of +/i, 'Summarize '],
      [/^(?:give me|provide(?: me with)?) an explanation of +/i, 'Explain '],
      [/^(?:give me|provide(?: me with)?) a list of +/i, 'List '],
      [/^determine whether or not +/i, 'Determine whether '],
    ];
    for (const [pattern, replacement] of phrases) {
      if (pattern.test(short)) {
        short = short.replace(pattern, replacement);
        break;
      }
    }
    if (!/\S +\S/.test(short)) short = task;
  }
  const candidate = [short, ...facts].join('\n');
  return candidate.length < text.length ? candidate : text;
}
if (typeof module !== 'undefined') module.exports = Object.assign(optimizeRequest, {predictIntent});
