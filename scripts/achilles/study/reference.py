"""Offline R43 comparison poses from the packed high-detail idle meshes.

Native model axes are +X to the fighter's left, +Y up and +Z forward. Both
actors have the same 1.05 runtime scale, omitted here to match model units.
The origin is the root at tick zero. Keep the actual foot height and stance.
"""

import hashlib
import json
from pathlib import Path
import sys

import numpy as np


R43 = Path(__file__).resolve().parents[3] / "artifacts/boris-r43-dec22/workspace"
sys.path.insert(0, str(R43))
try:
    from scripts.achilles.native_audit import transform, worlds
    from scripts.ssb64_model import model_files
finally:
    sys.path.pop(0)


# The two matched R43 character.bin and animations/IDLE.bin pairs.
REFERENCES = (
    ("Achilles", "Achilles · R43", 2383,
     "f315b7b4fec3b67ee05110e230e18991c0a05309b78c4559500cea52da2791c7",
     "55a66250bd7a31a101ed186c605920f3235509bf1873e17789ac0b213439e822"),
    ("CuChulainn", "Cú Chulainn · R43", 4302,
     "a9a3919d45760ef1fa602bddd605de65bc090113671632a546d5067a6ef3acc4",
     "24d8dd2c013f5a9f9f7487a7783c0646d7b4bced832756af91d7b34f99ccf6bf"),
)


def _color(triangle, texture):
    """Approximate unlit vertex shading and RGBA16 diffuse with one face color."""
    rgb = np.array([corner[4][:3] for corner in triangle.corners], dtype=float)
    if texture is not None:
        # Three interior samples avoid contamination across tile boundaries.
        weights = np.full((3, 3), 1 / 6) + np.eye(3) / 2
        uv = np.array([corner[3] for corner in triangle.corners]) - triangle.tile_ul
        u, v = np.floor(weights @ uv).astype(int).T
        texels = texture[v.clip(0, texture.shape[0] - 1), u.clip(0, texture.shape[1] - 1)]
        rgb = (weights @ rgb) * texels[:, :3] / 255
    return "#" + np.rint(rgb.mean(axis=0)).astype(np.uint8).tobytes().hex()


def _idle(directory, label, count, model_hash, idle_hash):
    package = R43 / "extra_characters" / directory
    profile = json.loads((package / "profile.json").read_bytes())
    donor = profile["donor"]
    fighter = model_files.load(
        package / "main.bin", package / "character.bin",
        main_int_head=donor["main"]["table_head"],
        main_ext_head=donor["main"]["resource_head"],
        char_int_head=donor["character"]["table_head"],
    )
    idle = (package / "animations/IDLE.bin").read_bytes()
    if (hashlib.sha256(fighter.char).hexdigest() != model_hash
            or hashlib.sha256(idle).hexdigest() != idle_hash):
        raise ValueError(f"Expected the R43 mesh and idle for {directory}")
    pose = worlds(profile, idle, 0)
    detail = fighter.details["hi"]
    # Use only the normal joint lists. Alternate weapons and taunt displays
    # stored elsewhere in the resource are not active in this pose.
    geometry, _ = model_files.decode_model(
        fighter, detail["joints"], detail["mobjs"],
        [(joint.index, joint.dl) for joint in detail["joints"]],
    )
    if len(geometry.tris) != count:
        raise ValueError(f"Incomplete {label} geometry, found {len(geometry.tris)} triangles")
    textures = {}
    for key, mat in geometry.materials.items():
        if mat["tex_on"]:
            width, height = model_files.texture_dimensions(mat["size"], mat["wrap"])
            textures[key] = model_files.decode_texture(
                fighter.char, mat["img"], *mat["tile"], width, height, mat["pal"])

    vertices, indices, faces = [], {}, []
    for tri in geometry.tris:
        face = []
        for joint, xyz, *_ in tri.corners:
            if (joint, xyz) not in indices:
                indices[joint, xyz] = len(vertices)
                vertices.append([round(x, 4) for x in transform(pose[joint], xyz)])
            face.append(indices[joint, xyz])
        faces.append([*face, _color(tri, textures.get(tri.material))])
    return {"name": label, "v": vertices, "f": faces}


def export(out):
    """Write both static, unlit reference poses without opening a Blender scene."""
    poses = [_idle(*spec) for spec in REFERENCES]
    out.mkdir(parents=True, exist_ok=True)
    (out / "references.json").write_text(
        json.dumps(poses, separators=(",", ":"), allow_nan=False), encoding="utf-8")
