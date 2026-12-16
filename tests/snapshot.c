/* Small bridge for PyGObject, which cannot marshal GskRenderNode yet.
 * Build with cc -shared -fPIC tests/snapshot.c -o snapshot.so $(pkg-config --cflags --libs gtk4)
 */
#include <gtk/gtk.h>
char *widget_snapshot(GtkWidget *widget) {
  GdkPaintable *paintable = gtk_widget_paintable_new(widget);
  GtkSnapshot *snapshot = gtk_snapshot_new();
  gdk_paintable_snapshot(paintable, snapshot, gtk_widget_get_width(widget), gtk_widget_get_height(widget));
  GskRenderNode *node = gtk_snapshot_free_to_node(snapshot);
  g_object_unref(paintable);
  if (!node) return g_strdup("");
  GBytes *bytes = gsk_render_node_serialize(node);
  char *text = g_strndup(g_bytes_get_data(bytes, NULL), g_bytes_get_size(bytes));
  g_bytes_unref(bytes);
  gsk_render_node_unref(node);
  return text;
}
void widget_snapshot_free(char *text) { g_free(text); }
