<p align="center"><img src="docs/images/title.jpg" alt="The title screen: NoMemory in coloured cards, and Professor Goldie, a goldfish in a tweed suit" width="100%"></p>

<h1 align="center">NoMemory</h1>
<p align="center"><b>The memory game you will never remember.</b><br>In your browser, in 2D and 3D, in English and Swedish.</p>

You know the rules: turn two cards, and if they match you keep them. You also know the feeling of losing to a six-year-old. Here you can lose to a goldfish.

## What is in it

- **216 cards** in 18 categories. A silly series for kids (owls, cinnamon buns, a pig driving a bus) and a sober one for grown-ups (cars, bikes, clothes, sports, food, pets, work, computers and phones). Or everything mixed.
- **No two games alike.** Every deal picks new categories and avoids the pictures you have just seen.
- **Alone, against the computer, together at one screen, or online** with a four-letter code.
- **Nine rulesets**, from Classic to Evil twins, Words and Chaos. Or make your own.
- **Six difficulties**, from Super easy to Insane.
- **The Tour of Forgetting:** 35 levels in seven places, with a boss in each.
- **Six opponents** with a real, and really bad, memory. They only know what they have seen.
- **Music that is composed while you play**, different for every place and level, and sound effects for everything.
- **Short films**, a demo mode, a top 10 list and built-in help.
- **Phones, tablets, computers and 4K televisions**, with touch, mouse, keyboard or game controller.

## Play

You need [Go](https://go.dev/dl/) 1.24 or later.

```bash
git clone https://github.com/rom/NoMemory.git && cd NoMemory && make build
```
```bash
./bin/nomemory
```

Open <http://localhost:8080> and pick a language with the flags in the top right corner. To let phones and the TV in too, on a port of your choice:

```bash
./bin/nomemory -listen 0.0.0.0 -port 9000
```

## Pictures

| | |
|---|---|
| ![A 2D game at the beach with cards for grown-ups](docs/images/beach.jpg) | ![A 3D game in the garden](docs/images/garden3d.jpg) |
| 2D at the beach, cards for grown-ups | 3D in the garden |
| ![A pair is found in the café](docs/images/match.jpg) | ![A 3D game in the lounge](docs/images/lounge3d.jpg) |
| A pair! | 3D in the lounge |
| ![Choosing rules, difficulty and place](docs/images/setup.jpg) | ![The tour with its levels](docs/images/tour.jpg) |
| Choose series, rules, difficulty and place | The Tour of Forgetting |
| ![The built-in help](docs/images/help.jpg) | ![The result with stars](docs/images/result.jpg) |
| Help, always one tap away | Three stars |

<p align="center"><img src="docs/images/phone1.jpg" width="24%" alt="Title on a phone"> <img src="docs/images/phone2.jpg" width="24%" alt="A game on a phone"> <img src="docs/images/phone3.jpg" width="24%" alt="A 3D game on a phone"> <img src="docs/images/phone4.jpg" width="24%" alt="Settings on a phone"></p>

### The opposition

<p align="center"><img src="docs/images/cast.jpg" width="100%" alt="The six characters"></p>

**Professor Goldie** has a doctorate in something. **Gnorman** remembers where he put his hat. **Karin**, **Granny Gunvor** and **Disco Dennis** are quite good, each in their own way. **Ella Phant** forgets nothing. Nothing.

## Documentation

| | |
|---|---|
| [Installation](docs/INSTALL.md) | Building, service, HTTPS with your own or Let's Encrypt certificates, reverse proxy |
| [Usage](docs/USAGE.md) | Playing, keys, every setting |
| [Design](docs/DESIGN.md) | Architecture, how the pictures are made |
| [Security](docs/SECURITY.md) | Landlock, seccomp, capabilities, systemd, SELinux, AppArmor |
| [Arcade](docs/ARCADE.md) | Running in [arcadelauncher](https://github.com/rom/arcadelauncher) |

## Licence

GPL-3.0, see [LICENSE](LICENSE). The bundled libraries and fonts have their own licences in `web/vendor`. All pictures, models, films, music and bad jokes are made for this game.
