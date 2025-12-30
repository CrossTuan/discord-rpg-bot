from cores import create_core, swap_core
from runes import RuneSystem, build_core_rune, RuneType
from stats import CharacterStats


def test_swap_detaches_and_applies_core_stats_and_runes():
    system = RuneSystem()

    old_core = create_core("Ruined Core", level=5, rune_system=system)
    old_core.runes.attach(build_core_rune(RuneType.VITALITY, level=1))

    new_core = create_core("Martial Core", level=10, rune_system=system)
    new_core.runes.attach(build_core_rune(RuneType.HARDEN, level=1))

    character = CharacterStats(hp=1, mp=1, temporary_shield=0)

    summary = swap_core(old_core, new_core, character)

    assert all(slot.is_empty() for slot in old_core.runes.slots)
    assert character.max_hp == new_core.definition.max_hp
    assert character.max_mp == new_core.definition.max_mp
    assert character.max_temporary_shield == new_core.definition.max_ts
    assert character.defense >= new_core.definition.defense
    assert character.resistance_slash == new_core.definition.resistance
    assert summary["core"] == new_core.definition.name
    assert "harden" in summary["runes"]
