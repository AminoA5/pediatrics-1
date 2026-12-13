/* ==========================================================================
   AHMED & LEQAA  ·  أحمد ولقاء
   --------------------------------------------------------------------------
   Everything you can personalise lives in THIS file. You never need to touch
   index.html, style.css or app.js.

   • Write a ♥ anywhere in a text and it turns into a little heart.
   • Wrap a word in <em>…</em> to make it italic + rose coloured.
   • Open the site with  ?edit  at the end (index.html?edit) to see every
     placeholder highlighted with a dotted line.
   • Lines marked  ✏️ EDIT  are placeholders waiting for your real details.
   ========================================================================== */

window.SITE = {

  /* ---------- Names ---------- */
  names: {
    him: "Ahmed",
    her: "Leqaa",
    himAr: "أحمد",
    herAr: "لقاء",
  },

  /* ---------- The song ----------
     Replace audio/sway.m4a with any other file (same name), or change the path. */
  song: {
    title: "Sway",
    artist: "Michael Bublé",
    src: "audio/sway.m4a",
    volume: 0.6,            // starting volume, 0 – 1
  },

  /* ---------- "Days of loving you" counter ----------
     ✏️ EDIT  Put the date you became a couple, like "2024-02-14", and a live
     counter appears in the last section. Leave it empty and it stays hidden. */
  startDate: "",

  /* ---------- Opening screen ---------- */
  gate: {
    eyebrow: "for the one I love",
    welcome: "Welcome to a little world I made <em>just for you</em>.",
    welcomeAr: "أهلًا بكِ في عالمنا الصغير",
    enter: "Enter Our World ♥",
    play: "Play Our Song ♥",
    quiet: "continue without music",
    loading: "Preparing something for you…",
  },

  /* ---------- Hero ---------- */
  hero: {
    eyebrow: "A little world, made for you",
    title: "You’re one of the <em>most beautiful things</em> that ever happened to me.",
    titleAr: "لقاء… أنتِ أجمل ما حدث لي",
    message: [
      "Leqaa, I made this little corner of the internet for one reason: so I could tell you, in a way you can come back to whenever you like, how much you mean to me.",
      "Every little moment with you means more than you know. I wish I could remind you every day how special you are to me. So until I can say it out loud again, let this be my reminder.",
      "If I had to choose again, I’d still choose you.",
    ],
    signature: "Ahmed",
    cta: "Our Story ♥",
    ctaHref: "#story",
    // Two photos shown in the hero (use the ids from PHOTOS below)
    photoMain: "cafe-glance",
    photoSecond: "sunny-sky",
  },

  /* ---------- Section headings ---------- */
  sections: {
    story: {
      eyebrow: "Our Story",
      title: "The way we <em>became us</em>",
      ar: "قصتنا",
      sub: "Every love story is made of small moments. Here are a few of ours.",
    },
    memories: {
      eyebrow: "Our Memories",
      title: "Little frames of <em>us</em>",
      ar: "ذكرياتنا",
      sub: "Tap any photo to hold the moment a little longer.",
    },
    reasons: {
      eyebrow: "Things I Love About You",
      title: "A few of the reasons <em>I love you</em>",
      ar: "أشياء أحبها فيكِ",
      sub: "There are far too many to count, but I’ll start here. Tap a card.",
    },
    surprises: {
      eyebrow: "Little Surprises",
      title: "Two small things <em>just for you</em>",
      ar: "مفاجآت صغيرة",
      sub: "Go on. Don’t be shy.",
    },
    letter: {
      eyebrow: "A Little Letter For You",
      title: "A Little Letter <em>For You</em>",
      ar: "رسالة صغيرة لكِ",
      sub: "I wrote it just for you. Open it when you’re ready.",
      hint: "Tap the envelope to open it",
      hintOpen: "Tap the envelope to close it",
    },
  },

  /* ==========================================================================
     OUR STORY – the timeline
     ✏️ EDIT  Replace each `date` and tweak the text with your real moments.
     `photo` is optional: use any id from PHOTOS below, or remove the line.
     `placeholder: true` marks things still to be personalised (?edit shows them).
     ========================================================================== */
  timeline: [
    {
      title: "The Beginning",
      date: "Your date here",                // ✏️ EDIT
      text: "Every love story has a first page. Somewhere between a hello and a hundred conversations, you went from someone I knew to someone I couldn’t imagine my days without.",
      placeholder: true,
    },
    {
      title: "Our Favorite Memories",
      date: "Your date here",                // ✏️ EDIT
      text: "The tables we’ve shared, the laughs we couldn’t hold back, the photos we never planned. They’re small things, but they’re my favorite things.",
      photo: "cafe-chin",
      placeholder: true,
    },
    {
      title: "Special Moments",
      date: "Your date here",                // ✏️ EDIT
      text: "Some moments arrive quietly and stay forever. The ones where you looked at me, and I thought: I am so lucky it’s you.",
      placeholder: true,
    },
    {
      title: "Little Things I Love About You",
      date: "Always",
      text: "The way you smile. The way you tease. The way a room feels warmer just because you’re in it. I notice all of it, and I never get tired of it.",
    },
    {
      title: "Moments I Wish Could Last Forever",
      date: "Every one of them",
      text: "If I could pause time, I’d pause it on days like these: sunshine, your head next to mine, and nowhere else I’d rather be.",
      photo: "sunny-sky",
    },
  ],

  /* ==========================================================================
     OUR MEMORIES – the gallery
     --------------------------------------------------------------------------
     TO ADD PHOTOS:  run  python3 tools/add-photos.py  your-photos/*.jpg
     It prepares the pictures and prints lines to paste here. (See README.md)

     id       a short unique name
     src      full-size image  (shown in the big viewer)
     thumb    small image      (shown in the grid)
     w, h     image size, used to keep the layout steady
     caption  the romantic caption  ✏️ EDIT any of them
     focus    what stays visible when the photo is cropped, "x% y%"
     shape    "round" | "arch" | "polaroid"
     ========================================================================== */
  photos: [
    { id: "cafe-glance",      src: "photos/cafe-glance.webp",      thumb: "photos/thumbs/cafe-glance.webp",      w: 1012, h: 1800, caption: "That look. I’d know it anywhere.",   focus: "50% 30%", shape: "arch" },
    { id: "red-shirts",       src: "photos/red-shirts.webp",       thumb: "photos/thumbs/red-shirts.webp",       w: 1800, h: 1350, caption: "In red, side by side.",               focus: "50% 40%", shape: "polaroid" },
    { id: "university-steps", src: "photos/university-steps.webp", thumb: "photos/thumbs/university-steps.webp", w: 1226, h: 1800, caption: "Side by side, always.",               focus: "50% 55%", shape: "round" },
    { id: "sunny-sky",        src: "photos/sunny-sky.webp",        thumb: "photos/thumbs/sunny-sky.webp",        w: 1350, h: 1800, caption: "Under the open sky, with you.",       focus: "50% 60%", shape: "round" },
    { id: "cafe-chin",        src: "photos/cafe-chin.webp",        thumb: "photos/thumbs/cafe-chin.webp",        w: 1012, h: 1800, caption: "Sweet treats, sweeter company.",      focus: "50% 40%", shape: "arch" },
    { id: "sunny-bench",      src: "photos/sunny-bench.webp",      thumb: "photos/thumbs/sunny-bench.webp",      w: 1800, h: 1013, caption: "Sunlight, a bench, and you.",         focus: "50% 50%", shape: "round" },
    { id: "blue-seats",       src: "photos/blue-seats.webp",       thumb: "photos/thumbs/blue-seats.webp",       w: 1012, h: 1800, caption: "Quiet moments are better with you.", focus: "50% 45%", shape: "round" },
    { id: "pink-and-white",   src: "photos/pink-and-white.webp",   thumb: "photos/thumbs/pink-and-white.webp",   w: 1350, h: 1800, caption: "Your smile, in the softest light.",   focus: "50% 35%", shape: "polaroid" },
  ],

  /* ==========================================================================
     THINGS I LOVE ABOUT YOU – flip cards
     title / ar (Arabic title) / text (what the back of the card says)
     ========================================================================== */
  reasons: [
    { title: "Your smile",        ar: "ابتسامتك",        text: "It lights up everything around you, and somehow it always finds me exactly when I need it." },
    { title: "Your personality",  ar: "شخصيتك",          text: "Warm, real and completely you. I never have to guess who I’m with, and I love who that is." },
    { title: "Ordinary moments, made special", ar: "لحظاتنا العادية", text: "Waiting, walking, sitting in silence. With you, the plainest day turns into a memory." },
    { title: "Your laugh",        ar: "ضحكتك",           text: "It’s my favorite sound in the world. If I could, I’d keep it somewhere safe for the hard days." },
    { title: "Just by being there", ar: "وجودك",         text: "You don’t have to do anything at all. You being there is enough to make me happy." },
    { title: "The way you look at me", ar: "نظرتك",      text: "That soft side glance, half teasing, half tender. It gets me every single time." },
    { title: "Your silly faces",  ar: "تعبيراتك المضحكة", text: "The pouty lips, the playful looks, the side of you only I get to see. Please never change it." },
    { title: "How calm I feel with you", ar: "طمأنينتي معك", text: "Wherever we are, when you’re next to me I feel at ease. Like I’ve finally arrived somewhere." },
  ],

  /* ==========================================================================
     LITTLE SURPRISES
     ========================================================================== */
  surprises: {
    love: {
      eyebrow: "A tiny question",
      title: "Do you love me?",
      button: "Click if you love me ♥",
      buttonAgain: "Again? ♥",
      meter: "Love meter",
      // One reply per click. The last one fills the meter and sets the butterflies free.
      replies: [
        "I knew it. ♥",
        "Say it again. I like hearing it.",
        "Okay, now I’m blushing.",
        "You know I love you more, right?",
        "Fine, we both win. I love you, Leqaa. ♥",
      ],
    },
    heart: {
      eyebrow: "Something I keep inside",
      title: "My heart, wide open",
      button: "Open My Heart",
      buttonClose: "Close My Heart",
      message: "An open heart hides nothing, so here is the truth: you are my calm, my favorite person, and my favorite place to be. I love you, Leqaa, more than I know how to say.",
      messageAr: "بحبك يا لقاء",
    },
  },

  /* ==========================================================================
     A LITTLE LETTER FOR YOU
     ✏️ EDIT  Rewrite freely. One string = one paragraph.
     ========================================================================== */
  letter: {
    en: {
      greeting: "My dearest Leqaa,",
      body: [
        "I’ve started this letter so many times in my head, and every time I get stuck on the same thing: how do I put into words what you mean to me? So I’ll just be honest, the way I always want to be with you.",
        "You are one of the most beautiful things that ever happened to me. Not because of anything big or loud, but because of the little things. The way you smile. The way your laugh makes an ordinary day feel lighter. The way you can sit beside me and say nothing at all, and somehow everything feels okay.",
        "I don’t tell you often enough how special you are. I wish I could remind you every single day, on the good days and especially on the hard ones. You make my world softer, and you turn ordinary moments into things I want to keep forever.",
        "Thank you for being you. Thank you for every moment, even the silly ones, especially the silly ones. I keep all of them close to my heart.",
        "I don’t know everything the future holds. But I know this: if I had to choose again, I would still choose you. Every time, without thinking twice.",
      ],
      closing: "With all my love, today and always,",
      signature: "Ahmed",
    },
    ar: {
      greeting: "لقاء حبيبتي،",
      body: [
        "بدأتُ هذه الرسالة في خيالي مرات كثيرة، وفي كل مرة أتوقف عند السؤال نفسه: كيف أضع في كلمات ما تعنيه لي؟ فقررتُ أن أكتب بصدق، كما أتمنى أن أكون معكِ دائمًا.",
        "أنتِ من أجمل الأشياء التي حدثت لي. ليس لشيء كبير أو صاخب، بل للتفاصيل الصغيرة: ابتسامتكِ، وضحكتكِ التي تجعل اليوم العادي أخفّ وأجمل، وجلوسكِ بجانبي بصمتٍ يجعل كل شيء يبدو بخير.",
        "لا أقول لكِ كثيرًا كم أنتِ مميزة، وأتمنى لو أستطيع أن أذكّركِ بذلك كل يوم، في الأيام الجميلة وخاصةً في الأيام الصعبة. أنتِ تجعلين عالمي أكثر دفئًا، وتحوّلين اللحظات العادية إلى لحظات أتمنى أن تبقى إلى الأبد.",
        "شكرًا لأنكِ أنتِ. شكرًا لكل لحظة، حتى المضحكة منها، وخاصةً المضحكة منها، فأنا أحتفظ بها جميعًا قريبةً من قلبي.",
        "لا أعرف ما الذي يخبّئه المستقبل، لكنني أعرف شيئًا واحدًا: لو عاد بي الزمن واختار من جديد، فسأختاركِ أنتِ، في كل مرة، ودون أن أفكر مرتين.",
      ],
      closing: "بكل حبي، اليوم وكل يوم،",
      signature: "أحمد",
    },
  },

  /* ==========================================================================
     THE FINAL SURPRISE
     ========================================================================== */
  final: {
    eyebrow: "One last thing",
    ar: "بحبك",
    title: "If I had to choose again,<br><em>I’d still choose you.</em>",
    button: "One last surprise ♥",
    message: [
      "Whatever the future holds, I hope it holds you beside me.",
      "Thank you for every smile, every laugh, and every ordinary day you turned into something I’ll never forget.",
      "I love you, Leqaa. Today, tomorrow, and every day after that.",
    ],
    signature: "Forever yours, Ahmed",
    counterLabel: "of loving you, and counting",
    back: "Back to the beginning",
    footer: "Made with love by Ahmed, for Leqaa",
  },
};
