# Vino

A Linux DRM driver, written in Rust, for DisplayLink DL3 USB docks

## Some components are withheld

The block transform and the selection of changed strips are withheld while
Synaptics' patent allegations are disputed. Without them the driver cannot
encode a picture

I'm only holding them back because of Synaptics' legal threats and because I
can't fight them on an even footing. It isn't because I think they're right

See [what's missing](docs/whats-missing.md), and more at <https://vino.fireburn.co.uk>

## What's here

- `drivers/gpu/drm/vino/` and `Documentation/gpu/vino.rst`: the driver source
- `patches/rust/`: Rust binding patches the driver depends on
- `patches/drm-vino/`: the driver as a patch series, on top of those bindings

For a full kernel tree with all of this applied, use the `vino` branch of
<https://github.com/FireBurn/linux/tree/vino>

It compiles with three unused-code warnings. The KUnit tests have not been run
and this version has not been tried on a dock

## Licence

GPL-2.0, as marked in each file
