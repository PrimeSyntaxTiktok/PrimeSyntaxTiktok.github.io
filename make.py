import json, pathlib, shutil, subprocess, urllib.request, urllib.error

HERE = pathlib.Path(__file__).parent
site = HERE / "CARDCHAOS"
shutil.copy(site / "index.html", site / "auth.html")
(HERE / ".nojekyll").write_text("")
(HERE / "README.md").write_text("Redirige l'ancienne adresse /CARDCHAOS/ vers https://primesyntaxtiktok.github.io/TAPISNOIR/.\n", encoding="utf-8")

cred = subprocess.run(["git", "credential", "fill"], input="protocol=https\nhost=github.com\n\n", capture_output=True, text=True).stdout
token = next(l.split("=", 1)[1] for l in cred.splitlines() if l.startswith("password="))


def api(method, url, body=None):
    req = urllib.request.Request("https://api.github.com" + url, method=method, data=json.dumps(body).encode() if body else None,
                                 headers={"Authorization": "Bearer " + token, "Accept": "application/vnd.github+json", "User-Agent": "redir", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, json.loads(r.read() or b"null")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()


print(api("POST", "/user/repos", {"name": "PrimeSyntaxTiktok.github.io", "description": "Redirections", "has_issues": False, "has_wiki": False, "has_projects": False})[0])

ME = ["-c", "user.name=PrimeSyntaxTiktok", "-c", "user.email=PrimeSyntaxTiktok@users.noreply.github.com"]
def git(*a):
    subprocess.run(["git", *a], cwd=HERE, check=True)
git("init", "-b", "main")
git("add", "-A")
git(*ME, "commit", "-m", "Redirection de l'ancienne adresse CARDCHAOS vers TAPISNOIR\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>")
git("remote", "add", "origin", "https://github.com/PrimeSyntaxTiktok/PrimeSyntaxTiktok.github.io.git")
git("push", "-u", "origin", "main")

code, pages = api("GET", "/repos/PrimeSyntaxTiktok/PrimeSyntaxTiktok.github.io/pages")
if code == 404:
    code, pages = api("POST", "/repos/PrimeSyntaxTiktok/PrimeSyntaxTiktok.github.io/pages", {"source": {"branch": "main", "path": "/"}})
print("pages", code, pages if isinstance(pages, str) else pages.get("html_url"))
