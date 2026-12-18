// A bounded edit to prose only. Never reconstruct a request from keywords.
function optimizeRequest(text) {
  if (text.length > 16384 || /[\r\n\u2028\u2029`{}<>]|\b(?:verbatim|literal|exact wording|unchanged|this (?:message|prompt|sentence))\b/i.test(text)) return text;
  const shorter = text.replace(/^(?:(?:hi|hello|hey)[,!] +)?(?:i (?:would like|need|want) you to |i was wondering if you could |(?:could|can|would) you (?:please )?|please )(?=(?:find|trace|compare|explain|identify|review|assess|list|summarize|show|check|locate|describe|calculate|return|give|write|create|build|fix|test|analyze) +)/i, '');
  // A trailing question mark can change an imperative into a capability question.
  return shorter === text || shorter.endsWith('?') || !/\S +\S/.test(shorter) ? text : shorter;
}
if (typeof module !== 'undefined') module.exports = optimizeRequest;
