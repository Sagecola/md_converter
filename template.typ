// Typst 模板 - 基于 template.docx 样式
// 小四 = 12pt, 五号 = 10.5pt

#set page(
  paper: "a4",
  margin: (
    left: 3.175cm,
    right: 3.175cm,
    top: 2.54cm + 1.2cm,
    bottom: 2.54cm + 1.2cm,
  ),
  header: context {
    set text(size: 10.5pt)
    grid(
      columns: (1fr, 1fr),
      align(left)[海拓环境],
      align(right)[技术部 2026年],
    )
    v(0pt)
    line(length: 100%, stroke: 0.5pt)
  },
  footer: context {
    set text(size: 10.5pt)
    line(length: 100%, stroke: 0.5pt)
    v(0pt)
    grid(
      columns: (1fr, auto),
      align(left)[科技改善环境 创新成就未来],
      align(right)[
        第 #counter(page).display() 页，共 #counter(page).final().first() 页
      ],
    )
  },
)

// 正文字体设置 - 小四 12pt
#set text(
  font: ("Times New Roman", "SimSun"),
  size: 12pt,
  lang: "zh",
)

// 段落格式 - 行距，首行缩进2字符
#set par(
  first-line-indent: (amount: 2em, all: true),
  leading: 1em,
  justify: true,
)

// 标题自动编号（从二级开始）
#set heading(numbering: (..levels) => {
  let nums = levels.pos()
  if nums.len() == 1 {
    none
  } else {
    nums.slice(1).map(str).join(".")
  }
})

// 一级标题：居中、16pt、加粗、无编号
#show heading.where(level: 1): it => {
  set align(center)
  set text(size: 16pt, weight: "bold")
  set par(first-line-indent: (amount: 0em, all: false), leading: 1.25em)
  v(1.5em)
  it.body
  v(0.75em)
}

// 二级标题：14pt、加粗、带编号
#show heading.where(level: 2): it => {
  set text(size: 14pt, weight: "bold")
  set par(first-line-indent: (amount: 0em, all: false), leading: 1.25em)
  v(1em)
  it
  v(0.5em)
}

// 三级标题：12pt、加粗、带编号
#show heading.where(level: 3): it => {
  set text(size: 12pt, weight: "bold")
  set par(first-line-indent: (amount: 0em, all: false), leading: 1.25em)
  v(0.75em)
  it
  v(0.25em)
}

// 代码块样式
#show raw.where(block: true): it => {
  set text(font: ("JetBrains Mono", "Consolas"), size: 10.5pt)
  set par(leading: 1.5em, first-line-indent: (amount: 0em, all: false))
  block(
    width: 100%,
    fill: rgb("#f5f5f5"),
    inset: 10pt,
    radius: 4pt,
    it,
  )
}

// 行内代码
#show raw.where(block: false): it => {
  set text(font: ("JetBrains Mono", "Consolas"), size: 10.5pt)
  box(
    fill: rgb("#f0f0f0"),
    inset: (x: 3pt, y: 0pt),
    outset: (y: 3pt),
    radius: 2pt,
    it,
  )
}

// 引用块样式
#set quote(block: true)
#show quote: it => {
  set text(style: "italic")
  block(
    stroke: (left: 2pt + rgb("#666")),
    inset: (left: 10pt, top: 8pt, bottom: 8pt),
    it,
  )
}

// 列表样式
#set list(indent: 2em)
#set enum(indent: 2em)

// 图片样式
#show image: it => block(width: 100%)[
  #align(center)[#it]
]

// 表格样式
#set table(
  stroke: 0.5pt,
  align: center + horizon,
  inset: (x: 8pt, y: 6pt),
)

#show figure.where(kind: table): set text(size: 10.5pt)
#show figure.where(kind: table): it => {
  v(0.5em)
  it
  v(0.5em)
}

// 正文内容
$body$
