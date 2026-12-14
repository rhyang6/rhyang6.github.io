# Rui Heng Yang: personal website

Author: Rui Heng Yang

## Open locally

- Open `index.html` directly in a browser with the repository files in place. Its Photography links open the local `hobbies.html`, which you can also open directly. (Source: index.html:17-19,52,399,422, hobbies.html:10-19,42-92)
- Open `Rui-Heng-Yang-Website.html` directly in a browser to view the detached homepage. It includes the homepage styles, scripts, images, diagrams and downloadable CV. The gallery lives on its own page, and both Photography links in the export open the [online gallery](https://rhyang6.github.io/hobbies.html). (Source: build_single.py:14-26,44-58,69-78, Rui-Heng-Yang-Website.html:587,934)

The RA-DP system diagram under Publications opens in the figure viewer offline in either homepage. With JavaScript disabled, the source homepage opens the full-size JPEG and the detached homepage downloads it. (Source: index.html:290-297,413-422, main.js:60-89, build_single.py:48-58, Rui-Heng-Yang-Website.html:831)

In either homepage, external profiles, papers, project pages, code, datasets, model weights, demo videos and the RoboDyna arcade require an internet connection when opened. (Source: index.html:76-86,97-131,205-347, build_single.py:44-60)

## Edit and rebuild

- Edit `index.html` for the biography, research, career and education, publications, patent applications and their links. Homepage images and diagrams live in `assets/figs/`. To update the CV, replace `assets/Rui_Heng_Yang_CV.pdf`. (Source: index.html:54-88,91-395)
- Edit `hobbies.html` for albums, dates, photo links and alt text. Add images under `assets/photos/` and point the link and image paths to the corresponding file. Shared colours and type are in `styles.css`. Gallery layout and viewer behavior are in `gallery.css` and `gallery.js`. (Source: hobbies.html:10-14,35-92, styles.css:2-19)

From the repository root, use Python 3 to regenerate the detached homepage after changing its HTML, `styles.css`, `theme.js`, `main.js` or a homepage asset. The builder and tests use the Python standard library. (Source: index.html:18-19,422, build_single.py:9-26,44-58,69-82, tests/test_build_single.py:7-15)

```sh
python3 build_single.py
python3 -B -m unittest discover -s tests -v
```

The tests build on temporary copies and check inlining, publication records and links, embedded asset bytes, and preservation of the previous export when a required input is missing. (Source: tests/test_build_single.py:31-123)

## Research stills

- `assets/figs/faster-wam-demo.webp` is the [Faster-WAM rollout still](https://teamfasterwam.github.io/Faster-WAM/assets/rollouts/fasterwam/000s.webp).
- `assets/figs/robodyna-demo.jpg` is the [RoboDyna Load Train base still](https://robodyna.github.io/robodyna/figures/load_train_base.jpg).

Public reuse permission for these stills remains unverified. [Faster-WAM project page](https://teamfasterwam.github.io/Faster-WAM/#rollouts), [RoboDyna project page](https://robodyna.github.io/robodyna/#benchmark).
