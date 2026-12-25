"""What a family of videos shares lives in avlib, not in the first script that needed it."""

import ntsc_color
import rf_broadcast
from avlib import color_scene, rf_scene, scene


def test_the_color_appendices_build_on_one_act_engine():
    # Appendices B2 and B3 start from this, as the tape chapters start from avlib.tape_scene.
    assert ntsc_color.ActScene is color_scene.ActScene and issubclass(color_scene.ActScene, scene.ActScene)
    for helper in ("stage_of", "clock", "line_stage", "separation_stage", "sweep", "full_line"):
        assert hasattr(color_scene.ActScene, helper), helper
    assert ntsc_color.AFTERGLOW == color_scene.AFTERGLOW == 0.5


def test_the_radio_appendices_build_on_one_act_engine():
    # Appendix D starts from this.
    assert rf_broadcast.ActScene is rf_scene.ActScene and issubclass(rf_scene.ActScene, scene.ActScene)
    for helper in ("stage_of", "clock", "lines", "sweep", "reveal", "swap", "bring", "town", "sound"):
        assert hasattr(rf_scene.ActScene, helper), helper


def test_the_shared_engines_name_nothing_they_do_not_import():
    # A class moved out of a script keeps working only if everything it names came with it.
    import ast
    import builtins
    import inspect

    for module in (color_scene, rf_scene):
        tree = ast.parse(inspect.getsource(module))
        defined = set(dir(builtins)) | {"self", "cls"}
        for node in ast.walk(tree):
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                defined |= {(alias.asname or alias.name).split(".")[0] for alias in node.names}
            elif isinstance(node, (ast.FunctionDef, ast.ClassDef)):
                defined.add(node.name)
            elif isinstance(node, ast.arg):
                defined.add(node.arg)
            elif isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store):
                defined.add(node.id)
        used = {node.id for node in ast.walk(tree) if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load)}
        assert used - defined == set(), (module.__name__, used - defined)
