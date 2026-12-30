import json,math,os,urllib.request,collections,pathlib
U="marufbytes"; TOK=os.environ.get("GITHUB_TOKEN","")
def get(url):
 r=urllib.request.Request(url,headers={"Accept":"application/vnd.github+json","User-Agent":"profile-stats",**({"Authorization":f"Bearer {TOK}"} if TOK else {})})
 return json.load(urllib.request.urlopen(r,timeout=30))
repos=[];p=1
while True:
 d=get(f"https://api.github.com/users/{U}/repos?per_page=100&page={p}"); repos+=d
 if len(d)<100: break
 p+=1
own=[r for r in repos if not r["fork"]]
stars=sum(r["stargazers_count"] for r in own)
def total(q): return get("https://api.github.com/search/"+q)["total_count"]
commits=total(f"commits?q=author:{U}")
prs=total(f"issues?q=author:{U}+type:pr")
issues=total(f"issues?q=author:{U}+type:issue")
pr_items=get(f"https://api.github.com/search/issues?q=author:{U}+type:pr&per_page=100")["items"]
commit_items=get(f"https://api.github.com/search/commits?q=author:{U}&per_page=100")["items"]
contrib=max(len({i["repository"]["full_name"] for i in commit_items}),len({i["repository_url"] for i in pr_items}))
repo_lang=collections.Counter(r["language"] for r in own if r["language"])
commit_lang=collections.Counter()
for r in sorted(own,key=lambda x:x["pushed_at"],reverse=True)[:30]:
 if not r["language"]: continue
 try:
  cs=get(f"https://api.github.com/repos/{r['full_name']}/commits?author={U}&per_page=100")
  commit_lang[r["language"]]+=len(cs)
 except Exception: pass
if not commit_lang: commit_lang=repo_lang
PAL_D=["#5BA8D9","#7EC8E3","#71C9CE","#A6B1E1","#C9D6F2"]
PAL_L=["#3E93C4","#5FB4D9","#4FB8BE","#8B9BD8","#A9BCE8"]
def donut(data,pal):
 total=sum(data);a=-90;out=[]
 for i,v in enumerate(data):
  sweep=v/total*360;x1=320+62*math.cos(math.radians(a));y1=125+62*math.sin(math.radians(a));a2=a+sweep
  x2=320+62*math.cos(math.radians(a2));y2=125+62*math.sin(math.radians(a2))
  out.append(f'<path d="M {x1:.1f} {y1:.1f} A 62 62 0 {1 if sweep>180 else 0} 1 {x2:.1f} {y2:.1f}" fill="none" stroke="{pal[i]}" stroke-width="30"/>');a=a2+1.5
 return "".join(out)
def lang_card(title,counter,dark):
 top=counter.most_common(5);pal=PAL_D if dark else PAL_L
 bg="#1A1B27" if dark else "#FFFFFF";border="#30363D" if dark else "#B9C9D6"
 title_c="#DBE2EF" if dark else "#1F6FA8";leg="#DBE2EF" if dark else "#243447"
 rows="".join(f'<rect x="24" y="{68+i*26}" width="12" height="12" rx="2" fill="{pal[i]}"/><text x="44" y="{78+i*26}" font-family="Segoe UI,Arial" font-size="14" fill="{leg}">{l}</text>' for i,(l,v) in enumerate(top))
 return f'<svg xmlns="http://www.w3.org/2000/svg" width="420" height="220" viewBox="0 0 420 220"><rect x="1" y="1" width="418" height="218" rx="8" fill="{bg}" stroke="{border}"/><text x="24" y="38" font-family="Segoe UI,Arial" font-size="18" fill="{title_c}">{title}</text>{rows}{donut([v for l,v in top],pal)}</svg>'
ICON="M12 .297c-6.63 0-12 5.373-12 12 0 5.303 3.438 9.8 8.205 11.385.6.113.82-.258.82-.577 0-.285-.01-1.04-.015-2.04-3.338.724-4.042-1.61-4.042-1.61C4.422 18.07 3.633 17.7 3.633 17.7c-1.087-.744.084-.729.084-.729 1.205.084 1.838 1.236 1.838 1.236 1.07 1.835 2.809 1.305 3.495.998.108-.776.417-1.305.76-1.605-2.665-.3-5.466-1.332-5.466-5.93 0-1.31.465-2.38 1.235-3.22-.135-.303-.54-1.523.105-3.176 0 0 1.005-.322 3.3 1.23.96-.267 1.98-.399 3-.405 1.02.006 2.04.138 3 .405 2.28-1.552 3.285-1.23 3.285-1.23.645 1.653.24 2.873.12 3.176.765.84 1.23 1.91 1.23 3.22 0 4.61-2.805 5.625-5.475 5.92.42.36.81 1.096.81 2.22 0 1.606-.015 2.896-.015 3.286 0 .315.21.69.825.57C20.565 22.092 24 17.592 24 12.297c0-6.627-5.373-12-12-12"
def stats_card(dark):
 rows=[("Total Stars:",stars),("Total Commits:",commits),("Total PRs:",prs),("Total Issues:",issues),("Contributed to:",contrib)]
 bg="#1A1B27" if dark else "#FFFFFF";border="#30363D" if dark else "#B9C9D6"
 title="#7EC8E3" if dark else "#1F6FA8";label="#DBE2EF" if dark else "#243447";num="#7EC8E3" if dark else "#1F6FA8";icon="#FFFFFF" if dark else "#243447"
 r="".join(f'<text x="24" y="{72+i*28}" font-family="Segoe UI,Arial" font-size="14" fill="{label}">{a}</text><text x="150" y="{72+i*28}" font-family="Segoe UI,Arial" font-size="14" font-weight="600" fill="{num}">{b}</text>' for i,(a,b) in enumerate(rows))
 return f'<svg xmlns="http://www.w3.org/2000/svg" width="420" height="220" viewBox="0 0 420 220"><rect x="1" y="1" width="418" height="218" rx="8" fill="{bg}" stroke="{border}"/><text x="24" y="38" font-family="Segoe UI,Arial" font-size="18" font-weight="600" fill="{title}">Stats</text>{r}<g transform="translate(268,58) scale(4.6)"><path fill="{icon}" d="{ICON}"/></g></svg>'
base=pathlib.Path("assets");base.mkdir(exist_ok=True)
for dark,suf in [(True,"dark"),(False,"light")]:
 (base/f"lang-commit-{suf}.svg").write_text(lang_card("Top Languages by Commit",commit_lang,dark))
 (base/f"lang-repo-{suf}.svg").write_text(lang_card("Top Languages by Repo",repo_lang,dark))
 (base/f"stats-{suf}.svg").write_text(stats_card(dark))
print(stars,commits,prs,issues,contrib)
