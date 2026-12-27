// Gun Game's own page. It reads and sets the settings in mod.json; the rule script reads the same ones when a match
// starts (rules/gungame). What a page can do: the game's docs/MODS.md, "A mod's own page".
"use strict";

const guns = settings.all().filter(s => s.id.startsWith("gun_")).map(s => ({ id: s.id, title: s.title }));
const KILLS = settings.all().find(s => s.id === "kills").options.map(o => o.value);
const isIn = gun => settings.get(gun.id) === "on";

function opened() {
    for (const gun of guns)
        page.add("ladder", `<panel id="row_${gun.id}" class="rung"><label id="at_${gun.id}" class="place"/><label class="grow">${page.escape(gun.title)}</label><toggle id="${gun.id}"/></panel>`);
    show();
    page.focus("more");
}

function show() {
    const kills = settings.get("kills"), ladder = guns.filter(isIn);
    page.set("kills", "text", kills);
    page.set("less", "disabled", kills === KILLS[0]);
    page.set("more", "disabled", kills === KILLS[KILLS.length - 1]);
    page.set("falls", "checked", settings.get("falls") === "on");
    for (const gun of guns) {
        const at = ladder.indexOf(gun);
        page.set(gun.id, "checked", at >= 0);
        // Two guns are the least there is to climb.
        page.set(gun.id, "disabled", at >= 0 && ladder.length <= 2);
        page.set("at_" + gun.id, "text", at >= 0 ? at + 1 : "");
        page.set("row_" + gun.id, "class", at >= 0 ? "rung" : "rung out");
    }
    page.set("count", "text", `${ladder.length} GUNS, ${ladder.length * kills} FRAGS`);
    page.set("path", "text", `${ladder[0].title} FIRST, ${ladder[ladder.length - 1].title} LAST`);
}

function clicked(id) {
    const at = KILLS.indexOf(settings.get("kills"));
    if (id === "less" && at > 0) settings.set("kills", KILLS[at - 1]);
    if (id === "more" && at < KILLS.length - 1) settings.set("kills", KILLS[at + 1]);
    if (id === "reset") settings.reset();
    if (id === "done") return page.close();
    show();
}

function changed(id, value) {
    settings.set(id, value === "true" ? "on" : "off");
    show();
}
