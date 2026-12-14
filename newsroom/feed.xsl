<?xml version="1.0" encoding="UTF-8"?>
<xsl:stylesheet version="1.0" xmlns:xsl="http://www.w3.org/1999/XSL/Transform">
  <xsl:output method="html" encoding="UTF-8" indent="yes"/>
  <xsl:template match="/rss/channel">
    <html lang="en">
      <head>
        <meta charset="UTF-8"/>
        <meta name="viewport" content="width=device-width, initial-scale=1"/>
        <title><xsl:value-of select="title"/> — RSS Feed</title>
        <style>
          :root{color-scheme:light dark}*{box-sizing:border-box}body{margin:0;background:#f3f6fb;color:#182230;font:16px/1.6 system-ui,-apple-system,Segoe UI,sans-serif}.wrap{max-width:850px;margin:48px auto;padding:0 20px}.top{background:#14263d;color:white;padding:30px;border-radius:18px}.eyebrow{color:#a9c7ee;text-transform:uppercase;letter-spacing:.12em;font-size:12px;font-weight:700}.top h1{margin:8px 0;font-size:clamp(26px,5vw,38px);line-height:1.2}.top p{color:#d7e3f1;margin:8px 0 0}.feed{display:grid;gap:14px;margin:22px 0}.item{background:white;border:1px solid #dce4ee;border-radius:14px;padding:22px}.item h2{font-size:20px;line-height:1.35;margin:0 0 8px}.item h2 a{color:#174f91;text-decoration:none}.item h2 a:hover{text-decoration:underline}.date{font-size:13px;color:#64748b;margin-bottom:10px}.desc{color:#334155;margin:0}.foot{font-size:13px;color:#64748b;margin:24px 2px}a{overflow-wrap:anywhere}@media(prefers-color-scheme:dark){body{background:#101923;color:#e5edf6}.item{background:#192635;border-color:#34465a}.item h2 a{color:#8fc4ff}.desc{color:#c6d3e1}.date,.foot{color:#a7b6c7}}@media(max-width:600px){.wrap{margin:20px auto}.top,.item{padding:20px}}
        </style>
      </head>
      <body>
        <main class="wrap">
          <header class="top">
            <div class="eyebrow">Official RSS feed</div>
            <h1><xsl:value-of select="title"/></h1>
            <p><xsl:value-of select="description"/></p>
          </header>
          <section class="feed">
            <xsl:for-each select="item">
              <article class="item">
                <h2><a><xsl:attribute name="href"><xsl:value-of select="link"/></xsl:attribute><xsl:value-of select="title"/></a></h2>
                <div class="date"><xsl:value-of select="pubDate"/></div>
                <p class="desc"><xsl:value-of select="description"/></p>
              </article>
            </xsl:for-each>
          </section>
          <p class="foot">This page is a browser-friendly view of the RSS feed. Subscribe using this feed URL in your preferred RSS reader: <a href="https://ibrahimawwab.github.io/newsroom/feed.xml">RSS feed</a>.</p>
        </main>
      </body>
    </html>
  </xsl:template>
</xsl:stylesheet>
