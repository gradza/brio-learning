// Mini renderer ala React: h(type, props, ...children) + renderToString —
// membuktikan aliran props, defaultProps, children, dan conditional rendering.
function h(type, props, ...children) { return { type, props: props || {}, children: children.flat() }; }
function render(el) {
  if (el == null || el === false) return "";
  if (typeof el === "string" || typeof el === "number") return String(el);
  if (typeof el.type === "function") {
    const C = el.type; const props = { ...(C.defaultProps || {}), ...el.props, children: el.children };
    return render(C(props));
  }
  const attrs = Object.entries(el.props).map(([k, v]) => ` ${k}="${v}"`).join("");
  return `<${el.type}${attrs}>${el.children.map(render).join("")}</${el.type}>`;
}
module.exports = { h, render };
