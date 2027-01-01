using System.Collections;
using System.Reflection;
using System.Runtime.CompilerServices;
using SoccerModMvp;

internal static class MenuNavigationChecks
{
    internal static void Run()
    {
        static void Check(bool condition, string why) { if (!condition) throw new Exception(why); }

        Check(MenuText.EscapeHtml("<font color='red'>Bob & Co</font>") == "&lt;font color='red'&gt;Bob &amp; Co&lt;/font&gt;",
            "Markup characters in names must be escaped.");
        Check(MenuText.EscapeHtml("Jörg ⚽ Müller") == "Jörg ⚽ Müller" && MenuText.EscapeHtml("Admin") == "Admin",
            "Umlauts, emoji and plain labels must stay exactly as typed.");
        Check(MenuText.EscapeHtml(null) == "" && MenuText.EscapeHtml("") == "", "Missing text renders as empty.");
        Check(MenuText.EscapeHtml("&amp;") == "&amp;amp;", "Escaping is literal, never interpreted.");

        var memory = new MenuPageMemory();
        Check(memory.Enter("Unknown") == 0, "A menu never visited opens on page one.");
        memory.Leave("Misc", 2);
        Check(memory.Enter("Misc") == 2, "A toggle that re-opens its menu returns to the same page.");
        Check(memory.Enter("Misc") == 0, "A remembered page is used once, not forever.");

        memory.Leave("Main", 1);
        memory.Leave("Admin", 2);
        memory.Leave("Settings", 3);
        Check(memory.Enter("Admin") == 2, "Back returns to the parent's page.");
        Check(memory.Enter("Settings") == 0, "Returning to a parent forgets the pages visited below it.");
        Check(memory.Enter("Main") == 1 && memory.Depth == 0, "Back to the root restores its page and empties the trail.");

        memory.Leave("A", 1);
        memory.Leave("B", 1);
        memory.Leave("A", 3);
        Check(memory.Depth == 2 && memory.Enter("A") == 3 && memory.Enter("B") == 1,
            "Leaving a menu again replaces its older entry.");

        for (var i = 0; i < 40; i++) memory.Leave("menu" + i, i);
        Check(memory.Depth == MenuPageMemory.MaximumDepth && memory.Enter("menu0") == 0 && memory.Enter("menu39") == 39,
            "The trail is bounded and keeps the most recent menus.");
        memory.Leave("negative", -4);
        Check(memory.Enter("negative") == 0, "Invalid pages are clamped to page one.");
        memory.Leave("x", 1);
        memory.Clear();
        Check(memory.Depth == 0 && memory.Enter("x") == 0, "Clearing forgets the whole trail.");
        Check(MenuText.PageLabel("Next", 0, 3, false) == "Next (1/3)", "First page indicator");
        Check(MenuText.PageLabel("Prev", 2, 3, false) == "Prev (3/3)", "Final page indicator");
        Check(MenuText.PageLabel("Back", 0, 1, false) == "Back", "Single page has no counter");
        Check(MenuText.PageLabel("Next", 0, 2, true) == "Next", "Classic already has a counter");

        var keys = new MenuKeyHistory();
        Check(!keys.Repeated(1, 2, "bind", 1), "First bind");
        Check(!keys.Repeated(2, 2, "radio", 1.01), "Players are independent");
        Check(keys.Repeated(1, 2, "radio", 1.02), "Radio duplicate");
        Check(!keys.Repeated(1, 2, "radio", 1.03), "Next press starts a new pair");
        Check(keys.Repeated(1, 2, "bind", 1.04), "Reverse duplicate");
        Check(!keys.Repeated(2, 2, "radio", 1.05), "Repeated same-source keys work");
        Check(!keys.Repeated(2, 3, "bind", 1.06), "Different digit");
        Check(!keys.Repeated(2, 3, "radio", 1.4), "Outside double-input window");
        Check(!keys.Repeated(2, 3, "bind", 0), "Map clock reset");
        keys.Remove(2);
        Check(!keys.Repeated(2, 3, "radio", 0.01), "Reused slot");
        keys.Clear();
        Check(!keys.Repeated(2, 3, "bind", 0.02), "Renderer reset");
        CheckPages();
        Console.WriteLine("Menu text, page memory and number input checks passed.");
    }

    private static void CheckPages()
    {
        const BindingFlags hidden = BindingFlags.NonPublic | BindingFlags.Instance;
        var type = typeof(SoccerModMvpPlugin);
        var plugin = RuntimeHelpers.GetUninitializedObject(type);
        var model = type.GetNestedType("NumberMenu", BindingFlags.NonPublic)!;
        var menu = Activator.CreateInstance(model)!;
        var mode = type.GetField("_menuRenderMode", hidden)!;
        var add = model.GetMethod("AddInfo")!;
        for (int i = 1; i <= 9; i++) add.Invoke(menu, [$"Item {i}"]);
        var keyPages = type.GetMethod("BuildKeyMenuPages", hidden)!;
        if (((IList)keyPages.Invoke(plugin, [menu])!).Count != 1)
            throw new Exception("A nine-item radio root fits on one page.");
        add.Invoke(menu, ["Item 10"]);
        if (((IList)keyPages.Invoke(plugin, [menu])!).Count != 2)
            throw new Exception("A tenth option needs a second page.");
        foreach (var renderer in new[] { "Plain", "Html" })
        {
            mode.SetValue(plugin, Enum.Parse(mode.FieldType, renderer));
            var pages = (IList)type.GetMethod("BuildMenuPages", hidden)!.Invoke(plugin, [menu, false])!;
            var draw = type.GetMethod(renderer == "Plain" ? "BuildMenuPlainText" : "BuildMenuHtml",
                BindingFlags.NonPublic | BindingFlags.Static)!;
            for (int i = 0; i < pages.Count; i++)
            {
                var text = (string)draw.Invoke(null, ["Test", pages[i]])!;
                var lines = text.Split(renderer == "Plain" ? "\n" : "<br>");
                if (lines.Length > (renderer == "Plain" ? 4 : 8) ||
                    !text.Contains($"({i + 1}/{pages.Count})"))
                    throw new Exception($"Missing page number or clipped {renderer} menu: {text}");
            }
        }
    }
}
