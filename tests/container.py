"""Start the built image of a challenge for a test class. See README.md in this folder."""
import http.cookiejar
import os
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ENGINE = os.environ.get("ENGINE", "podman")
PREFIX = os.environ.get("PREFIX", "glassbox-test")
APACHE_CONF = Path(__file__).resolve().parent / "apache.conf"


def engine(*args):
    done = subprocess.run([ENGINE, *args], stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT, text=True, timeout=120)
    if done.returncode:
        raise RuntimeError(f"{ENGINE} {' '.join(args)}: {done.stdout}")
    return done.stdout.strip()


def image(test_file):
    """The image of the challenge that a test file belongs to."""
    return f"{PREFIX}-challenge-{Path(test_file).parent.name}"


class Challenge:
    """Combine with unittest.TestCase in a test file inside the folder of a challenge.

    The class gets one fresh container of that challenge: `self.base` is its address,
    `self.container` its id for engine("exec", ...), `self.folder` the folder. Every test
    method gets its own `self.browser` (cookies).
    """

    def __init_subclass__(cls):
        super().__init_subclass__()
        file = Path(sys.modules[cls.__module__].__file__)
        cls.folder = file.parent
        if "image" not in vars(cls):
            cls.image = image(file)

    @classmethod
    def setUpClass(cls):
        # The engine picks a free port, so runs do not collide.
        cls.container = engine("run", "-d", "--pull=never", "-p", "127.0.0.1::80",
                               "-v", f"{APACHE_CONF}:/etc/apache2/conf-enabled/zz-tests.conf:ro,z",
                               cls.image)
        cls.addClassCleanup(engine, "rm", "-f", "-v", cls.container)
        cls.base = f"http://{engine('port', cls.container, '80/tcp').splitlines()[0]}/"
        deadline = time.monotonic() + 60
        while True:   # Apache starts last, after the database
            try:
                urllib.request.urlopen(cls.base + "pico.min.css", timeout=5).close()
                return
            except OSError as error:
                if time.monotonic() > deadline:
                    raise RuntimeError(f"no answer: {error}\n{engine('logs', cls.container)}")
                time.sleep(0.5)

    def setUp(self):
        cookies = urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar())
        self.browser = urllib.request.build_opener(cookies)

    def fetch(self, url, form=None):
        data = None if form is None else urllib.parse.urlencode(form).encode()
        try:
            with self.browser.open(self.base + url, data, timeout=60) as answer:
                return answer.read()
        except urllib.error.HTTPError as error:
            self.fail(f"{url} answers {error.code}")
