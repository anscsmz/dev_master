/** @type {import('tailwindcss').Config} */
// Tailwind 配置文件：扩展 TP 品牌设计 token（见 UI/UX 规范 §2）
export default {
  // 扫描范围：HTML 与所有 tsx 中的类名才会被生成
  content: ['./index.html', './src/**/*.{ts,tsx}'],
  theme: {
    extend: {
      // 品牌色板（金棕 + 米色 + 墨色）
      colors: {
        ink: '#1f1b16', // 墨色：标题/深色底
        gold: '#b8915a', // 主金色：行动点/强调
        goldd: '#9c7a44', // 深金：hover 态
        ivory: '#faf7f2', // 米白：页面背景
        sand: '#efe9e0', // 沙色：辅助底/分割线
        stone: '#6b6155', // 石灰：正文
      },
      // 字体族：标题用衬线（Noto Serif SC），正文用无衬线（Noto Sans SC）
      // 字体文件可通过 @fontsource 本地引入，此处先声明回退栈
      fontFamily: {
        serif: ['"Noto Serif SC"', 'Georgia', 'serif'],
        sans: ['"Noto Sans SC"', 'system-ui', 'sans-serif'],
      },
    },
  },
  plugins: [],
}
