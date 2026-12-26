# bpm

The big ping monitor: ping as a heart monitor, written in [Blood](https://github.com/anomalyco/blood) and drawn in red. Every reply is a beat, the big number is the latest reply time, and a ping that gets no reply is a flat line.

<p align="center"><img src="../previews/bpm.gif" width="420" alt="A terminal running bpm: a red heartbeat trace, one beat per ping reply, with the reply time in big red numbers, and a lost ping drawn as a flat line"></p>

It is the same picture as [`cli-kit monitor`](../README.md#ping-as-a-heart-monitor), frame for frame, in one color. The name is Felipe Coury's idea.

## Run it

You need the Blood compiler, which is early and changes fast. This was built with 0.0.23.

```sh
cd bpm
blood run
blood run -- github.com
blood run -- 1.1.1.1 10
blood run -- --demo
```

With no name it pings 1.1.1.1. It keeps going until you press Ctrl-C, or give it a number and it stops after that many pings. `--demo` plays ten replies, one of them lost, and needs no network.

To keep a program you can run from anywhere:

```sh
blood build
./bpm
```

## Good to know

It runs the real `ping`, one a second. The trace runs about a second behind, because ping only says a reply is lost a second later. It needs a window at least 43 wide and 21 tall, and it honors `NO_COLOR`. Tested on macOS only.
