import * as T from "three";
const V = T.Vector3,
  vec = (...p) => new V(...p);
export function rotation(q) {
  const axis = vec(...q.slice(3)),
    th = axis.length();
  return th
    ? new T.Quaternion().setFromAxisAngle(axis.normalize(), th)
    : new T.Quaternion();
}
export function scene(canvas, an, surface, select) {
  const renderer = new T.WebGLRenderer({
    canvas,
    alpha: true,
    antialias: true,
    powerPreference: "high-performance",
  });
  renderer.setPixelRatio(Math.min(devicePixelRatio, 1.6));
  renderer.localClippingEnabled = true;
  const world = new T.Scene(),
    cam = new T.OrthographicCamera(-1, 1, 1, -1, 0.01, 160);
  const section = new T.Plane(vec(0, 1, 0), 3.6),
    cut = new T.Plane(vec(0, 1, 0), 0);
  const add = (o) => (world.add(o), o);
  const keyLight = add(new T.DirectionalLight(0xfff6e8, 2.25)),
    rim = add(new T.DirectionalLight(0xc8ecff, 2.6));
  add(new T.HemisphereLight(0xf2f6ff, 0x9ab3dc, 1.12));
  function geometry(p, i) {
    const g = new T.BufferGeometry();
    g.setAttribute("position", new T.Float32BufferAttribute(p, 3));
    if (i) g.setIndex(i);
    g.computeVertexNormals();
    return g;
  }
  function body(data, color, planes) {
    const mat = new T.MeshStandardMaterial({
      color,
      roughness: 0.29,
      clippingPlanes: planes,
      side: T.DoubleSide,
    });
    return add(new T.Mesh(geometry(data.p, data.i), mat));
  }
  const tooth = body(an.tooth, 0xfff4e2, [section]),
    bone = body(an.bone, 0xab8c74, [cut, section]);
  bone.material.roughness = 0.88;
  bone.material.onBeforeCompile = (s) => {
    s.vertexShader =
      "varying vec3 coord;\n" +
      s.vertexShader.replace(
        "#include <begin_vertex>",
        "#include <begin_vertex>\n coord = position;",
      );
    s.fragmentShader =
      "varying vec3 coord;\n" +
      s.fragmentShader.replace(
        "#include <color_fragment>",
        `#include <color_fragment>
   vec3 cell=floor(coord*18.);
   float g=fract(sin(dot(cell,vec3(19.79, 7.97, 54.97)))*43758.5453);
   diffuseColor.rgb *= (0.77+0.32*g)*(gl_FrontFacing?1.0:0.66);`,
      );
  };
  function layer(tris) {
    const g = geometry(tris),
      colors = new T.BufferAttribute(new Float32Array(tris.length), 3);
    g.setAttribute("color", colors);
    const mat = new T.MeshPhongMaterial({
      vertexColors: true,
      side: T.DoubleSide,
      clippingPlanes: [section],
      polygonOffset: true,
      polygonOffsetUnits: -3,
      polygonOffsetFactor: -2,
      shininess: 27,
      specular: 0x132126,
    });
    return add(new T.Mesh(g, mat));
  }
  const shell = layer(an.tri),
    fem = layer(surface.tri);
  const wire = add(
    new T.LineSegments(
      new T.WireframeGeometry(shell.geometry),
      new T.LineBasicMaterial({
        color: 0x051925,
        transparent: true,
        opacity: 0.14,
        clippingPlanes: [section],
      }),
    ),
  );
  const fibers = new T.BufferGeometry();
  const lines = new T.BufferAttribute(new Float32Array(an.sites.length * 6), 3);
  fibers.setAttribute("position", lines);
  const hairs = add(
    new T.LineSegments(
      fibers,
      new T.LineBasicMaterial({
        color: 0xc2faf2,
        opacity: 0.32,
        transparent: true,
        clippingPlanes: [section],
      }),
    ),
  );
  hairs.frustumCulled = false;
  const pin = add(
    new T.Mesh(
      new T.SphereGeometry(0.09, 16, 12),
      new T.MeshBasicMaterial({ color: 0xffffff, clippingPlanes: [section] }),
    ),
  );
  const halo = new T.Mesh(
    new T.SphereGeometry(0.14, 16, 12),
    new T.MeshBasicMaterial({
      color: 0x091322,
      side: T.BackSide,
      clippingPlanes: [section],
    }),
  );
  pin.add(halo);
  let az,
    el,
    zoom,
    last,
    drag,
    views = [],
    selected,
    stamp;
  function reset() {
    az = 0.31;
    el = 0.15;
    zoom = 1;
  }
  reset();
  const ray = new T.Raycaster();
  canvas.onpointerdown = (e) => {
    drag = [e.clientX, e.clientY, az, el];
    canvas.setPointerCapture(e.pointerId);
  };
  canvas.onpointermove = (e) => {
    if (!drag) return;
    az = drag[2] - (e.clientX - drag[0]) * 0.012;
    el = T.MathUtils.clamp(drag[3] + (e.clientY - drag[1]) * 0.01, -1.42, 1.42);
    render();
  };
  canvas.onpointercancel = () => (drag = null);
  canvas.onpointerup = (e) => {
    if (!drag) return;
    const click = Math.hypot(e.clientX - drag[0], e.clientY - drag[1]) < 5;
    drag = null;
    if (!click) return;
    let box = canvas.getBoundingClientRect(),
      w = box.width / views.length,
      x = e.clientX - box.left,
      j = Math.floor(x / w);
    if (!views[j]) return;
    const mesh = views[j].fe ? fem : shell;
    if (!views[j].fields) return;
    pose(mesh, views[j]);
    mesh.updateMatrixWorld();
    ray.setFromCamera(
      new T.Vector2(
        (x / w - j) * 2 - 1,
        1 - (2 * (e.clientY - box.top)) / box.height,
      ),
      cam,
    );
    const hit = ray
      .intersectObject(mesh)
      .find((h) => section.distanceToPoint(h.point) >= 0);
    if (hit) select(hit.faceIndex);
  };
  canvas.onwheel = (e) => {
    e.preventDefault();
    zoom = T.MathUtils.clamp(zoom * Math.exp(-e.deltaY * 0.001), 0.65, 4);
    render();
  };
  function pose(o, v) {
    o.position.set(...v.q.slice(0, 3));
    o.quaternion.copy(v.rot);
  }
  function render(ar, opts) {
    const prior = views;
    if (ar) {
      views = ar;
      last = opts;
      selected = opts.site;
    }
    if (!last || !canvas.clientWidth) return;
    const { clip, open, fiber, palette, lo, hi } = last;
    // Reuse the last rendered framebuffer only for identical geometry and color values.
    // Labels, force plots, exposure clocks and CSV still advance at every record.
    const key = [
      clip,
      open,
      fiber,
      last.field,
      lo,
      hi,
      az,
      el,
      zoom,
      selected,
      canvas.clientWidth,
      canvas.clientHeight,
      views.length,
    ].join("/");
    if (
      ar &&
      key === stamp &&
      ar.every(
        (v, i) =>
          v.a === prior[i].a &&
          v.fields &&
          prior[i].fields &&
          v.q.every((x, j) => x === prior[i].q[j]) &&
          v.values.every((x, j) => x === prior[i].values[j]) &&
          (!fiber ||
            v.reduced ||
            v.fe ||
            v.fields.every((r, j) => r[3] === prior[i].fields[j][3])),
      )
    ) {
      ar.forEach((v, i) => {
        v.colors = prior[i].colors;
        v.lines = prior[i].lines;
      });
      return;
    }
    stamp = key;
    const w = canvas.clientWidth / views.length,
      h = canvas.clientHeight,
      mobile = innerWidth <= 760;
    if (
      renderer.domElement.width !==
        Math.floor(canvas.clientWidth * renderer.getPixelRatio()) ||
      renderer.domElement.height !== Math.floor(h * renderer.getPixelRatio())
    )
      renderer.setSize(canvas.clientWidth, h, false);
    const size =
      Math.min(
        (h * (mobile ? 0.6 : 0.91)) / 19.42,
        (w * (mobile ? 0.88 : 0.52)) / 7.55,
      ) * zoom;
    let dx = mobile ? 0 : w * 0.085,
      dy = mobile ? -15 : 5;
    cam.left = (-w / 2 - dx) / size;
    cam.right = (w / 2 - dx) / size;
    cam.top = (h / 2 + dy) / size;
    cam.bottom = (-h / 2 + dy) / size;
    cam.up.set(0, 0, 1);
    cam.position.set(
      50 * Math.sin(az) * Math.cos(el),
      -50 * Math.cos(az) * Math.cos(el),
      50 * Math.sin(el) - 1.4,
    );
    cam.lookAt(0, 0, -1.4);
    cam.updateProjectionMatrix();
    cam.updateMatrixWorld();
    keyLight.position.copy(vec(-5, 6, 6).applyQuaternion(cam.quaternion));
    rim.position.copy(vec(5, 3, -3).applyQuaternion(cam.quaternion));
    cut.constant = open ? 0 : 4;
    section.constant = -clip;
    renderer.setScissorTest(true);
    const pos = vec(),
      out = vec(),
      col = new T.Color();
    views.forEach((v, j) => {
      const mesh = v.fe ? fem : shell;
      shell.visible = !v.fe && !!v.fields;
      fem.visible = v.fe && !!v.fields;
      wire.visible = shell.visible;
      hairs.visible = wire.visible && fiber && !v.reduced;
      pose(mesh, v);
      pose(wire, v);
      pose(tooth, v);
      pin.visible = !!v.fields;
      if (v.fields && ar) {
        const colors = mesh.geometry.attributes.color;
        for (let i = 0; i < an.sites.length; i++) {
          const site = an.sites[i],
            idx = site[8],
            live = v.fe ? v.fields[2][i] : v.fields[idx][3];
          const scalar = v.values[i];
          if (scalar == null) col.set(0x455565);
          else
            col.copy(
              palette[
                Math.round(
                  T.MathUtils.clamp((scalar - lo) / (hi - lo), 0, 1) * 255,
                )
              ],
            );
          for (let k = 0; k < 3; k++)
            colors.setXYZ(i * 3 + k, col.r, col.g, col.b);
          if (hairs.visible) {
            pos.fromArray(site).applyQuaternion(v.rot).add(mesh.position);
            out
              .fromArray(site, 3)
              .multiplyScalar(site[6])
              .add(vec().fromArray(site));
            if (!live) out.copy(pos);
            pos.toArray(lines.array, i * 6);
            out.toArray(lines.array, i * 6 + 3);
          }
        }
        colors.needsUpdate = true;
        lines.needsUpdate = true;
        v.colors = colors.array.slice();
        if (hairs.visible) v.lines = lines.array.slice();
      } else if (v.fields) {
        const c = mesh.geometry.attributes.color;
        c.array.set(v.colors);
        c.needsUpdate = true;
        if (hairs.visible) {
          lines.array.set(v.lines);
          lines.needsUpdate = true;
        }
      }
      if (v.fe) {
        const start = selected * 9;
        pin.position
          .fromArray(surface.tri, start)
          .add(pos.fromArray(surface.tri, start + 3))
          .add(pos.fromArray(surface.tri, start + 6))
          .divideScalar(3);
      } else
        pin.position
          .fromArray(an.sites[selected])
          .applyQuaternion(v.rot)
          .add(mesh.position);
      renderer.setViewport(w * j, 0, w, h);
      renderer.setScissor(w * j, 0, w, h);
      renderer.render(world, cam);
      const ax = document.querySelectorAll(".axes")[j];
      if (ax) {
        const ctx = ax.getContext("2d");
        ctx.clearRect(0, 0, 120, 120);
        ctx.font = "20px Inter";
        ctx.textAlign = "center";
        ["#ff977b", "#64e6c0", "#83b6ff"].forEach((c, k) => {
          pos
            .set(0, 0, 0)
            .setComponent(k, 1)
            .transformDirection(cam.matrixWorldInverse);
          ctx.strokeStyle = ctx.fillStyle = c;
          ctx.lineWidth = 3;
          ctx.beginPath();
          ctx.moveTo(60, 60);
          ctx.lineTo(60 + pos.x * 36, 60 - pos.y * 36);
          ctx.stroke();
          ctx.fillText("XYZ"[k], 60 + pos.x * 49, 66 - pos.y * 49);
        });
      }
    });
    renderer.setScissorTest(false);
  }
  return { render, reset };
}
