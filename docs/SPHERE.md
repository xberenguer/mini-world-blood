# The Sphere

[Watch the faces](gallery/expressions.gif) · [Watch the other displays](gallery/exhibits.gif) · [Still gallery](GALLERY.md)

The screen is about 25 by 17 characters at the standard camera distance. Blood evaluates the visible hemisphere on a finer grid before choosing characters. The curved lip, roof in front and glass highlights stay in place. Only the broad color of the display lights the pavement.

## The plaza in the gallery

The map gives the Sphere a circular footprint and a height. Extruding that outline straight up left the rim of a flat roof visible above the display. [Survey preparation](../src/surveyglass.blood) checks [the mapped building](https://www.openstreetmap.org/way/976405284), gives it a curved height profile for the shadow, then draws a single glass surface over the concourse. The surrounding color is light reflected off the ground. The registered central city artwork already has its own roof and uses its original mask.

## What the references tell us

The [official gallery](https://www.thesphere.com/partnerships/gallery) shows examples of the exterior displays. It provides no running schedule. The game has its own drawings, paths, colors and timing. It does not stream, record or redistribute the shows. The small yellow faces are original pictograms. They interpret documented actions without copying the venue’s mascot.

| What you can see | Basis for the action |
| --- | --- |
| A nap, floating Zs and a smile on waking | [Snoozin’ and Smilin’](https://www.thesphere.com/partnerships/gallery/details?vId=873832180) and [the design team’s interview](https://neon.reviewjournal.com/?p=3312496) |
| Looking between the ground and the hotels, down at a passing train, up at a departure or over at a tee shot | [Local reporting on the movements](https://neon.reviewjournal.com/?p=3312585) and [the golf shot](https://neon.reviewjournal.com/?p=3312496). These are timed glances, independent of real vehicles. |
| A wink around sunrise, a yawn and morning coffee | [Sunrise account](https://neon.reviewjournal.com/?p=3317043), [2 News Nevada](https://www.2news.com/news/local/las-vegas-sphere-emoji-gets-official-name/article_36e7b5e0-f537-11ef-a179-df3e0aec084c.html) and [the venue](https://www.sphereentertainmentco.com/hello-my-name-is-orbi/) |
| Looking up into the night sky | [A collection of night and daytime appearances](https://www.youtube.com/watch?v=yPc84ywCaPM) |
| A sweat drop, a face sagging in the heat and sunglasses | [Review-Journal](https://neon.reviewjournal.com/?p=3312585) and [Advertising Week](https://advertisingweek.com/aw360/news/meet-orbi-the-iconic-las-vegas-sphere-emoji/8071). The summer window approximates hot afternoons. |
| Snowflakes, weekend party hat, Valentine hearts, Halloween fangs and New Year glasses | [Sphere’s account of the occasions](https://www.sphereentertainmentco.com/hello-my-name-is-orbi/). The date and weekday use Vegas time. |
| Soccer ball, popcorn, Earth at the boundary of day and night, holiday snow globe | [Campaign and art gallery](https://www.thesphere.com/partnerships/gallery) |
| Baseball stitching and October lantern | [Baseball appearance](https://www.reviewjournal.com/?p=3316863) and [the opening displays](https://www.explore.com/1354616/las-vegas-sphere-explained/). The baseball omits team marks. |
| Cubes, color fields, bubbles, a turning tunnel, coral and ribbons | [XO/Art](https://www.thesphere.com/xo-art). These use the subjects of documented works, with independent geometry. |

## Timing

[The scheduler](../src/domeclock.blood) chooses 20 different displays in each ten-minute block. Normal scenes last 21–39 seconds with a 1.6-second dissolve. Two slots are for yellow faces. The other new surfaces alternate between two groups, with occasional seasonal inserts. The date limits which ones appear on a given day. The local clock, sunrise, sunset, July 4 openings and the [last 30 seconds of the year](https://www.sphereentertainmentco.com/sphere-new-years-eve-celebration/) retain their cues.

Seeking to the same instant gives the same program. [Schedule tests](../src/domeqa.blood) check both Pacific clock changes, solar cues, duplicate scenes, seasonal windows and visible movement. [Expressions](../src/expressions.blood) and [other new surfaces](../src/exhibits.blood) use the same rendering path on Linux and macOS.
