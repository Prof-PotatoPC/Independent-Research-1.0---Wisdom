# Ligament Mechanics Lab

The browser prototype compares collagen cleavage under fixed strain and explores actuator retreat in a synthetic tooth socket. Its trials use assumed parameters. The [research index](../research/README.md) links the separate analyses of published measurements.

From the repository root, start the server and open `http://localhost:8000` in a browser.

```sh
python3 -m http.server 8000 --directory docs
```

Run the checks and reproduce the synthetic manuscript results using Node.js 20 or later.

```sh
node --test tests/model.test.mjs
node research/reproduce.mjs
```

[Model assumptions and source notes](../research/simulation-research.md) · [Prototype manuscript](../research/manuscript.md)
