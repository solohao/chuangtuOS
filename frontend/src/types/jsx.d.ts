// JSX类型扩展 - 移除三斜线指令避免类型冲突
declare namespace JSX {
  interface IntrinsicElements {
    [elemName: string]: any;
  }
}