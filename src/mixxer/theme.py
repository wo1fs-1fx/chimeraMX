"""ChimeraMX's look: Blender's theme in the Chimera family's colours and its typeface.

The colours are chimeraFX's (its ui/styles.css): graphite panels, silver text (labels a step softer), wells for
fields, and one accent, here ChimeraMX's red for chimeraFX's orange. A row of choices is a segmented control, a lighter
pill on a dark track, as in chimeraFX's Before / Split / After; what is on or chosen (a toggle, the active tool, a row
in a list) is a dark red with a red edge, as chimeraFX edges a chosen card in its orange; a field being edited has a
red edge; a menu item under the pointer is red. Corners a little rounder, menus with a deeper shadow. The typeface
is Archivo (assets/fonts, SIL Open Font License), the one chimeraFX's Studio is set in, and the top bar's corner shows
ChimeraMX's mark where Blender's logo was (brand_topbar).

apply() is called by the app template at every start, only in the app's own settings folder: a regular Blender that
loads the add-on keeps its own theme. Colours the theme uses for meaning (keyframes, drivers, axes, gizmos, Blender's
edit-mode selection) are left as Blender has them.
"""
import os

import bpy

VERSION = 2

GRAPHITE = '#1b1e21'      # app background, sidebars
HEADER = '#1d2024'        # headers, the top bar
RAISED = '#22262a'        # panels
RAISED_2 = '#262a2f'      # menus, popovers
WELL = '#15181a'          # fields, sliders' tracks, the timeline's scrub bar
EDGE = '#30353a'          # hairlines
EDGE_SOFT = '#292d32'     # boxes
BORDER = '#0f1113'        # between editors
SILVER = '#dadde0'        # text
TEXT_2 = '#b5babf'        # labels, header menus
PEWTER = '#8f969d'        # secondary text
LEAD = '#636a71'          # what is off
CTL = '#2a2f34'           # buttons
CTL_EDGE = '#383e45'      # their outline
PILL = '#434950'          # the chosen one in a row of choices
TOAST = '#2b3035'         # tooltips
SLIDER = '#474d54'        # a slider's fill
RED = '#ff5050'           # the accent: lines and marks (the playhead, what is selected, the text cursor)
RED_FILL = '#d33c42'      # the accent under white text: a toggle that is on, a menu item under the pointer
RED_SOFT = '#ff8a8d'      # the active one, lighter than the selected ones
RED_DIM = '#4f2428'       # a chosen row in a list
RED_ON = '#5a2529'        # a toggle that is on, the active tool: under a red edge
TRACK = '#1a1d20'         # a segmented control's track
PILL_ON = '#3d434a'       # its chosen segment
WHITE = '#ffffff'

FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets', 'fonts', 'Archivo-Variable.ttf')


def _rgb(h):
    return tuple(int(h[i:i + 2], 16) / 255.0 for i in (1, 3, 5))


def _set(obj, name, h, alpha=None):
    """Sets a colour from hex, keeping the property's own alpha unless one is given."""
    if obj is None or not hasattr(obj, name):
        return
    cur = getattr(obj, name)
    v = _rgb(h)
    if len(cur) == 4:
        v = v + (cur[3] if alpha is None else alpha,)
    setattr(obj, name, v)


# widget: (inner, inner_sel, item, outline, text, text_sel); None keeps Blender's
WIDGETS = {
    'wcol_regular': (CTL, RED_ON, None, CTL_EDGE, SILVER, WHITE),       # (a button drawn pressed in: on)
    'wcol_tool': (CTL, RED_ON, None, CTL_EDGE, SILVER, WHITE),
    'wcol_toolbar_item': (RAISED, RED_ON, None, CTL_EDGE, SILVER, WHITE),
    'wcol_radio': (TRACK, PILL_ON, None, EDGE, TEXT_2, WHITE),
    'wcol_toggle': (CTL, RED_ON, None, CTL_EDGE, SILVER, WHITE),
    'wcol_option': (WELL, RED_FILL, WHITE, CTL_EDGE, SILVER, WHITE),
    'wcol_num': (WELL, '#101214', PEWTER, EDGE, SILVER, WHITE),
    'wcol_numslider': (WELL, '#101214', SLIDER, EDGE, SILVER, WHITE),
    'wcol_text': (WELL, '#101214', None, EDGE, SILVER, WHITE),
    'wcol_menu': (CTL, PILL, SILVER, CTL_EDGE, SILVER, WHITE),
    'wcol_pulldown': (None, None, None, None, TEXT_2, WHITE),
    'wcol_menu_back': (RAISED_2, RED_FILL, SILVER, CTL_EDGE, PEWTER, WHITE),
    'wcol_menu_item': (None, RED_FILL, None, None, SILVER, WHITE),
    'wcol_tooltip': (TOAST, RED_FILL, SILVER, '#3c434a', SILVER, WHITE),
    'wcol_box': (WELL, None, None, EDGE_SOFT, SILVER, WHITE),
    'wcol_scroll': (None, None, '#4a5057', None, None, None),
    'wcol_progress': (WELL, RED_FILL, RED, EDGE, SILVER, WHITE),
    'wcol_list_item': (None, RED_DIM, None, None, SILVER, WHITE),
    'wcol_tab': (WELL, RAISED, WELL, WELL, PEWTER, WHITE),
    'wcol_pie_menu': (RAISED_2, RED_FILL, '#4a5057', CTL_EDGE, SILVER, WHITE),
}
# the edge of a widget that is on, chosen or being edited (chimeraFX: the accent's edge on a chosen card, a focus ring)
OUTLINE_SEL = ('wcol_regular', 'wcol_tool', 'wcol_toolbar_item', 'wcol_toggle', 'wcol_text', 'wcol_num',
               'wcol_numslider')
ROUNDER = ('wcol_regular', 'wcol_tool', 'wcol_toggle', 'wcol_radio', 'wcol_menu', 'wcol_text', 'wcol_num',
           'wcol_numslider', 'wcol_tooltip', 'wcol_menu_back', 'wcol_box', 'wcol_pie_menu')
SPACES = ('view_3d', 'graph_editor', 'dopesheet_editor', 'nla_editor', 'image_editor', 'sequence_editor', 'properties',
          'text_editor', 'node_editor', 'outliner', 'info', 'file_browser', 'console', 'clip_editor', 'topbar',
          'statusbar', 'spreadsheet', 'preferences')


def apply_theme(theme):
    ui = theme.user_interface
    for name, cols in WIDGETS.items():
        w = getattr(ui, name, None)
        if w is None:
            continue
        for field, h in zip(('inner', 'inner_sel', 'item', 'outline', 'text', 'text_sel'), cols):
            if h is not None:
                _set(w, field, h)
        if cols[3] is not None:
            _set(w, 'outline_sel', cols[3])
    _set(ui.wcol_text, 'item', RED, 0.35)                     # the selection in a text field
    _set(ui.wcol_list_item, 'outline_sel', RED, 0.6)
    for name in OUTLINE_SEL:
        _set(getattr(ui, name, None), 'outline_sel', RED)
    for name in ROUNDER:
        w = getattr(ui, name, None)
        if w is not None:
            w.roundness = 0.5
    for field, v in (('panel_roundness', 0.5), ('menu_shadow_fac', 0.45), ('menu_shadow_width', 12)):
        if hasattr(ui, field):
            setattr(ui, field, v)
    for field, h in (('panel_back', RAISED), ('panel_header', RAISED), ('panel_title', SILVER), ('panel_text', TEXT_2),
                     ('panel_active', RED), ('editor_border', BORDER), ('widget_text_cursor', RED)):
        _set(ui, field, h)
    _set(ui, 'panel_outline', WHITE, 0.05)
    _set(ui, 'editor_outline', WHITE, 0.06)
    _set(ui, 'editor_outline_active', WHITE, 0.14)
    st = ui.wcol_state
    _set(st, 'error', '#b3262c')
    _set(st, 'info', '#353b42')
    for name in SPACES:
        t = getattr(theme, name, None)
        sp = getattr(t, 'space', None)
        if sp is None:
            continue
        _set(sp, 'back', GRAPHITE)
        _set(sp, 'header', HEADER)
        for field in ('header_text', 'text', 'title'):
            _set(sp, field, SILVER)
        for field in ('header_text_hi', 'text_hi'):
            _set(sp, field, WHITE)
        _set(t, 'match', RED)
    g = getattr(theme.view_3d.space, 'gradients', None)
    if g is not None:
        try:
            g.background_type = 'SINGLE_COLOR'
        except Exception:
            pass
        _set(g, 'high_gradient', WELL)
        _set(g, 'gradient', WELL)
    v3 = theme.view_3d
    _set(v3, 'object_selected', RED)
    _set(v3, 'object_active', RED_SOFT)
    _set(theme.topbar.space, 'back', HEADER)
    _set(theme.statusbar.space, 'back', WELL)
    _set(theme.statusbar.space, 'text', PEWTER)
    _set(theme.statusbar.space, 'header_text', PEWTER)
    ol = theme.outliner
    _set(ol, 'active', RED_DIM)
    _set(ol, 'selected_highlight', '#33201f')
    _set(ol, 'selected_object', RED)
    _set(ol, 'active_object', RED_SOFT)
    _set(theme.dopesheet_editor, 'grid', WELL)
    anim = getattr(getattr(theme, 'common', None), 'anim', None)
    _set(anim, 'playhead', RED)
    rg = getattr(theme, 'regions', None)
    if rg is not None:
        _set(rg.sidebars, 'back', GRAPHITE)
        _set(rg.sidebars, 'tab_back', WELL)
        _set(rg.channels, 'back', GRAPHITE)
        _set(rg.channels, 'text', TEXT_2)
        _set(rg.channels, 'text_selected', RED_SOFT)
        _set(rg.scrubbing, 'back', WELL)
        _set(rg.scrubbing, 'text', PEWTER)
        _set(rg.asset_shelf, 'back', RAISED)
        _set(rg.asset_shelf, 'header_back', HEADER)


def apply_font(prefs):
    """Archivo for the interface: regular for widgets and tooltips, semibold for panel titles."""
    if os.path.isfile(FONT) and os.path.normpath(prefs.view.font_path_ui or '') != os.path.normpath(FONT):
        prefs.view.font_path_ui = FONT
    try:
        st = prefs.ui_styles[0]
        st.widget.character_weight = 400
        st.tooltip.character_weight = 400
        st.panel_title.character_weight = 600
    except Exception as e:
        print('ChimeraMX font weights:', e)


ICON = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets', 'icons', 'chimeramx_mark.png')
_ICONS = {'pcoll': None}
_TOPBAR = {'orig': None}


def mark_icon():
    """ChimeraMX's mark as an icon (assets/icons/chimeramx_mark.png, 32 px: the three triangles and the red node in
    solid blocks, as chimeraFX's panel icon draws them) -> its icon_value, 0 if it cannot load."""
    if _ICONS['pcoll'] is None:
        try:
            import bpy.utils.previews as previews       # (as: a bare import would make bpy a local name here)
            _ICONS['pcoll'] = previews.new()
            if os.path.isfile(ICON):
                _ICONS['pcoll'].load('mark', ICON, 'IMAGE')
        except Exception as e:
            print('ChimeraMX icon:', e)
            return 0
    pc = _ICONS['pcoll']
    return pc['mark'].icon_id if pc is not None and 'mark' in pc else 0


def _editor_menus(self, context):
    """Blender's top bar menus (bl_ui/space_topbar.py, TOPBAR_MT_editor_menus.draw, Blender 5.2), with ChimeraMX's mark
    where Blender's logo opens the Blender menu."""
    layout = self.layout
    if getattr(context.area, 'show_menus', False):
        icon = mark_icon()
        if icon:
            layout.menu('TOPBAR_MT_blender', text='', icon_value=icon)
        else:
            layout.menu('TOPBAR_MT_blender', text='', icon='BLENDER')
    else:
        layout.menu('TOPBAR_MT_blender', text='Blender')
    for name in ('TOPBAR_MT_file', 'TOPBAR_MT_edit', 'TOPBAR_MT_render', 'TOPBAR_MT_window', 'TOPBAR_MT_help'):
        layout.menu(name)


def brand_topbar():
    """The top bar's menus drawn by _editor_menus: only Blender's own first draw function is swapped, so menus others
    append (the ChimeraMX menu) stay. unbrand_topbar() puts Blender's back."""
    try:
        funcs = bpy.types.TOPBAR_MT_editor_menus._dyn_ui_initialize()
        if funcs and funcs[0] is not _editor_menus:
            _TOPBAR['orig'] = funcs[0]
            funcs[0] = _editor_menus
    except Exception as e:
        print('ChimeraMX top bar:', e)


def unbrand_topbar():
    try:
        funcs = bpy.types.TOPBAR_MT_editor_menus._dyn_ui_initialize()
        if funcs and funcs[0] is _editor_menus and _TOPBAR['orig'] is not None:
            funcs[0] = _TOPBAR['orig']
    except Exception as e:
        print('ChimeraMX top bar:', e)
    if _ICONS['pcoll'] is not None:
        import bpy.utils.previews as previews
        previews.remove(_ICONS['pcoll'])
        _ICONS['pcoll'] = None


def apply(prefs=None):
    prefs = prefs or bpy.context.preferences
    try:
        apply_theme(prefs.themes[0])
    except Exception as e:
        print('ChimeraMX theme:', e)
    try:
        apply_font(prefs)
    except Exception as e:
        print('ChimeraMX font:', e)
    brand_topbar()
