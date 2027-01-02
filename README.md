# cv

[![CV](https://github.com/connornmfinlay/cv/actions/workflows/cv.yml/badge.svg)](https://github.com/connornmfinlay/cv/actions/workflows/cv.yml)

My CV, built, checked and deployed by GitHub Actions.

**[Read it](https://connornmfinlay.github.io/cv/)** or **[download the PDF](https://connornmfinlay.github.io/cv/connor-finlay-cv.pdf)**

## How it works

```mermaid
flowchart LR
  A[Edit cv.yaml] --> B[Pull request]
  B --> C[Lint and unit tests]
  B --> D[Build page and PDF]
  D --> E[Check length, text<br>and private details]
  C --> F{Merge}
  E --> F
  F --> G[Deploy to<br>GitHub Pages]
  G --> H[Check every link]
  F -. version tag .-> I[Release with PDF]
```

- **Pull requests** attach the finished PDF, so a change can be read before it goes live.
- **Privacy check:** the build fails if a phone number, street address or blocked word appears. The blocked words are kept
  in a repository secret, and the log never says which one matched.
- **Links** are checked after each deploy and every Monday.
- **Permissions:** the workflow can only read by default. Only the deploy and release jobs can write, and actions are pinned to exact commits.

## Run it locally

Needs Python 3, Chrome or Chromium, and `pdftotext`.

```sh
pip install -r requirements.txt
python build.py             # writes site/
python tests/check.py       # length, readable text, private details
python tests/check_links.py
```

## Related projects

| Project | What its pipeline does |
|---|---|
| [agentwatch](https://github.com/connornmfinlay/agentwatch) | Unit tests, CodeQL, and integration tests against real monitoring servers |
| [k8s-recovery-lab](https://github.com/connornmfinlay/k8s-recovery-lab) | Builds a Kubernetes cluster, breaks it four ways and times the recovery |
| [Portfolio](https://github.com/connornmfinlay/connornmfinlay.github.io) | Builds live demos from my other repos and deploys them |
| [low-battery](https://github.com/connornmfinlay/low-battery) | Tests the game's rules, plays it in a real browser, then deploys it |
| [zap-testing-env](https://github.com/connornmfinlay/zap-testing-env) | Builds and starts a web security lab, then checks each site answers |
| [rpi-cluster](https://github.com/connornmfinlay/rpi-cluster) | Lints and syntax-checks Ansible playbooks |
