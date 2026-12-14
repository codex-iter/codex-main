export const mockData = {
  home: {
    hero: {
      established: "Est. 2016",
      hiringText: "WE ARE HIRING RIGHT NOW",
      hiringLink: "https://codexstart.codex-iter.in",
      title: "CODEX ITER:",
      subtitle1: "A DECADE",
      subtitle2: "OF CULTURE",
      description: "Built by developers. Driven by excellence. Fostering a legacy of technical mastery.",
      exploreBtn: "EXPLORE LEGACY",
      stackBtn: "OUR STACK",
      loadingText: "[CODEX_INITIALIZING...]",
      codeFrag1: "const codex = true;",
      codeFrag2: "while(alive) { code(); }"
    },
    about: {
      titlePart1: "A 10-Year",
      titlePart2: "Engine of",
      titleHighlight: "Growth",
      desc1: "Founded at the intersection of curiosity and ambition, CODEX ITER has evolved from a small circle of enthusiasts into a powerhouse of technical innovation.",
      desc2: "We don't just teach syntax; we build ecosystems. Our culture is rooted in peer-to-peer learning, where senior architects mentor first-year dreamers, creating a cycle of continuous improvement.",
      stats: [
        { value: "200+", label: "Alumni Leaders", span: 1 },
        { value: "150+", label: "Hackathons Won", span: 1 },
        { value: "1,000,000+", label: "Lines of Open Source Code", span: 2 }
      ]
    },
    domains: [
      {
        icon: "code_blocks",
        title: "Development",
        desc: "Full-stack mastery from legacy architectures to cutting-edge cloud native apps."
      },
      {
        icon: "neurology",
        title: "AI / ML",
        desc: "Pushing the boundaries of neural networks and predictive analytics."
      },
      {
        icon: "calculate",
        title: "CP",
        desc: "Optimizing algorithms and solving complex logic under intense pressure."
      },
      {
        icon: "brush",
        title: "Design",
        desc: "Where aesthetics meet functionality to create seamless user journeys."
      }
    ],
    updates: [
      {
        _id: "mock-update-1",
        type: "blog",
        date: "2023-10-12",
        title: "THE QUANTUM LEAP: WHY CODEX IS SHIFTING TO RUST.",
        desc: "An in-depth look at our core system migration and the performance gains we're seeing.",
        image: "https://lh3.googleusercontent.com/aida-public/AB6AXuBTEL9FpcDe6BRDcG8J48oR-CAWc90s464R-nU6lQDnC1LTZOuRMQAgALv2JMqv2RKKZqE-VV0R4pX1PYEkr2DQnePlbQBJYtnJ6nSGRY_uUrLjqVCtVwi4NxqsQp9GJmIyUVxRvd6mxo68JZX0WU84S4YCQFudqspgw7uykhi5sNe-RchojlTvWjkVdqPs8eWadgHeqClYukwQd4haFDyQSeu_R0XnhPoVrWwJW7SWPyScI3NA2yWa4kISTNJcXe8SSx9-bx94VeA",
        cta: "Read More"
      },
      {
        _id: "mock-update-2",
        type: "event",
        date: "2024-11-05",
        title: "ITER-HACK 2024: 48 HOURS OF NON-STOP INNOVATION.",
        desc: "Join 500+ participants for our flagship annual hackathon event. Prizes up to $5,000.",
        image: "https://lh3.googleusercontent.com/aida-public/AB6AXuDyJ4v4SWtrH2C3Btm4EXeItuDJR6801nLwHy8NKFS71tuOuCHXJKZ6UgQewSxEtJcTxuqUMlYfCMfWuHs5PDQcwYQB3Z_97sx55p-qtygOK66u6rvmw0Nbs8TVlzPCHjW5vNWxqqmVICn3oPArZ7U0l5UUo3EXGCQIS-mxGZtUQuY75ESQCmfF0MWYnCZJEUH9tysBfgTtxJOKFLZzPvzPx1Oiv7z8DlqxPTispXyeLah13zT3Ip5jaQ9tQZvVMacXAzW5LHm-e5Y",
        cta: "Register Now"
      },
      {
        _id: "mock-update-3",
        type: "event",
        date: "2024-09-20",
        title: "ALGO-WARS: THE SURVIVAL OF THE MOST OPTIMIZED.",
        desc: "Review the highlights from our most intense competitive programming contest yet.",
        image: "https://lh3.googleusercontent.com/aida-public/AB6AXuCf5Rn21Sh72TSwHNLyv6FsoTIB3qsjIrxtZuYTJ9bQomAnBkbXy4PmHUb50AfhSyGuXU-iBEspyEv9pRxPZjMYnDCyz_mzhqBrBi3mvflLrnm-aPQ4IMSbjSuPl9rMk9dSA2JJjNVtUc-Wr410cmOxDxjMpKUMmjNFtfySSgOZkQ_WLbu7wbRGRUQ5dgcuZdI0Kc5H1PVuX1qYyuQZe41k7tLZtvt9ufeQIemAfKE9cbpcvICG08a5GkRx-G6OHv1r38962h_z9ek",
        cta: "See Recap"
      }
    ]
  },
  blogs: {
    hero: {
      version: "v2.0.44_STABLE",
      titlePart1: "Developer",
      titlePart2: "Logs.exe",
      description: "Low-level insights into high-level engineering. Deep dives into kernel patterns, distributed systems, and modern UI brutalism."
    },
    categories: ["All_Posts", "Frontend", "Backend", "DevOps", "Web3"],
    posts: [
      {
        category: "Security",
        readTime: "12 MIN READ",
        date: "OCT 24, 2023",
        title: "Hardening Rust Microservices for Production",
        desc: "Exploring ownership patterns and unsafe blocks in mission-critical backend architecture.",
        image: "https://lh3.googleusercontent.com/aida-public/AB6AXuCbGTecD3Kh1zrt27BzqDbqKielHOhDKRBFr0fNzTTASLc8GCskYqOTIJrzNJnd8uCOIPAOeoXOePdW2BNtAI1cORvxsTqLs54KARuR7COH1Ls_wqcTzGjLhvWmtuyDElBvprRIJ5U0PTN4zM_49lHMKEMeYybTRygULnG1A9ICAp_mwe8xuIDb7yhKAAfibAsqSvCSjs-ZDfLxYJ4IoPdiq5TGub-wsgeyG6d0tYWJkAgzyB_ICVTbKpbZj4m6cxkbhVT_FwVFBPI",
        author: {
          name: "Alex Rivera",
          avatar: "https://lh3.googleusercontent.com/aida-public/AB6AXuDLnZnIxgFlNb4ZoZhVtS8IXKh2HqpVQmLqk2Iza_DERcb9eIFdcXDhn8MB_YCQtSi_Pen_Wt_Jlhf3H0jp1US_7PRE8BC9zCpnJAl36vgwlkDkI61kNj_wrp85vASnp-tUGr3JQ_ggw-ApaqGmtpaXifUxl_5b9CvOmmP_Wyn9t0wrsvmTKyA1WN6eG8I8Yls04PxEfcDSivXfRmynCSv6--okO1JJa81KgCbXvpgSYeReTwUjmKmOzzlZb48dT6BhReVxi66lswA"
        }
      },
      {
        category: "Frontend",
        readTime: "8 MIN READ",
        date: "OCT 20, 2023",
        title: "The Rise of Neo-Brutalist Design Systems",
        desc: "Why raw borders and high contrast are reclaiming the web from the 'clean' minimalism of 2010s.",
        image: "https://lh3.googleusercontent.com/aida-public/AB6AXuDM4alndOYwlud_nAaF3L4Q_QGMQXsg-1D2CHlNqzm2NgneVnEjP7pylK4RBKO-GxTNfnT-jNcp6atccotqFf5lFMbpM0WMLJKG7dAkL1W_QGU_ztUOx-fJxbFRnesMnpgnuxNwfj_JFEpGfIa6qsrwaxiK7xoDXbn7O6G6ApwQ_QkFXrYGLyFH4iHRwTLlEx9gOlE-eXDPoy2uCKdCrCflesty5p0uq9NpP1tCoXaEiof9LlOVrlAbhgcOiYVuD_mzNzs1-b1tcOI",
        author: {
          name: "Sarah Chen",
          avatar: "https://lh3.googleusercontent.com/aida-public/AB6AXuDP5j5KiT29u2Gw7xlaVPRBDISVx_F2hBhKoGT46h5gg_zhBKC9bmaHYHJl24jFzbF-WtROG5nMP2kH60xv84xLXoKZVDOjJbV2brPRyHxOtl_Dy_7Tz2lzRYveGDBZvIEIvUuBF7Hqo-6kCbTnke64E09CvLH_rhlbn9DzkCwKnEP3R1XyiL9z_9L789vwZMoXwGkoRSzt-B3fQ55JChbrzTQuOE0WDCWCYKG8Gky0cnJwbOShu9F3lqgt9mORYDuV-zuEno9toiw"
        }
      },
      {
        category: "DevOps",
        readTime: "15 MIN READ",
        date: "OCT 15, 2023",
        title: "Zero-Downtime Migration: A Horror Story",
        desc: "Moving 50TB of legacy data without dropping a single packet. Lessons from the edge.",
        image: "https://lh3.googleusercontent.com/aida-public/AB6AXuCziRr2oWar2UvRtPft0zVg14ym10aNBZratGP5pY1RjfXn3gGhrBbFTK5Gwsr2PsmekOm-bITRys5grXzEJuUZymIc0315CDxLAX0Ca7xL8do0ROvLJrM24NruBL_uwdifCeC9gqX5UFafqOtWiM2WLbqCyJutFdhqAFnLA13yja4NGU0hSCQ1-eWq2JScpuP53p-ybIlFZPpu83Nz5isjfmjpcLwv1zkUGZOt4i0HuoT1EYtjGCQXVB2uuRvRBiVtB5MqtHyg2jI",
        author: {
          name: "Jordan Wu",
          avatar: "https://lh3.googleusercontent.com/aida-public/AB6AXuCEdgcZIpVTb8fiUUBbVAHs3rfPspXhglf1tXkgBzcU8wxiHKElG3qbtfTcpsoITqiN4rMbeNVSF6kGGKDaig-Z70N7hGUY4Gzzlr4jpAUDSaKGYappJSsrK6nNdtWdiW-ZMTZUZhl-_q2Kt6LV2Y7h7FSbXoAzEPvNzl4bY-IiMLucB9HFiAumFaUVXKwSMlGx1DC18ZzWNXAePp3mZC1KZuWEIio1eZSy0PWLpLuWvUS3ZtSubIu5PpZ_XtJgmvYkMRJPqxn7wFY"
        }
      },
      {
        category: "Wasm",
        readTime: "6 MIN READ",
        date: "OCT 12, 2023",
        title: "WebAssembly Beyond the Browser",
        desc: "How Wasm is revolutionizing serverless computing and edge logic isolation.",
        image: "https://lh3.googleusercontent.com/aida-public/AB6AXuCt7bO77JirOT1bjQzF9ZtzqCid8T1A609a3YJ6YnZwOhAsH9-Ts2ppcgcmcKU1yQAErQ3_c2bptRlZn3yX1n0iuQlsL_cU2xeflKHN998VRdYHW99IBlzpEEjkmq95C9lDlxbqgqUzUP6Li4TqRCrwd8JHlv-ndHtnH0yU7r8Z0RT-UQfg4VFO1vkzv04I2Ol_ad1Vje9HZCM8YqzqUhsoKfL_hcgt2AMAN7WHDsprm-mWtZVPEfHJAR2oJ59yXwJ7ijsB7oWtnYU",
        author: {
          name: "Marcus Thorne",
          avatar: "https://lh3.googleusercontent.com/aida-public/AB6AXuDytllH4TuawjZUB_y-Y59FWlS2uAUDFVG8DevJ179to1nyruwCa5zMNW3HNSewff-qQj7T0O_XKyTkpimoqCIYZeVOUZDMhandgA28TpQ9ypR0RcuY05TfcHcuxbzbGFGgndh1ivWIL9r1yZfTx1JKgGdXmawYeld8Zp9w_mMC_9bDLVGQVBd8sI30HAYyQAY8E3KeymXNVq6J_q2ktQNJJWrA0XMN5jfGDoId72_u37w5dgtJl_pKqE_FGzqX07M14geNOfUe0gE"
        }
      },
      {
        category: "React",
        readTime: "10 MIN READ",
        date: "OCT 08, 2023",
        title: "Revisiting Higher Order Components in 2024",
        desc: "Are HOCs still relevant in the world of hooks and server components? A detailed analysis.",
        image: "https://lh3.googleusercontent.com/aida-public/AB6AXuCkgHCYuEqxjl0ecGoLwSf8KQA_i_0GedkMV2HkvSqd9S8SAEhBtLUngacoWYIuYKPNzlyMKxb-Mh_Od8V7dk6OLn81quq8gmJ6ZuwekrF0upAv305vqz-IKaOZ2hNVB3oCPe5uBSVkUeB1aaoscOSae4WhTTPgKHudojd9MiiBbyYjsHqPdPDH3F-K773tPWoCj4nruS4gaQ0bn4lvrlM5XwXn-lwN8byuXKdxQxpFq45yhn_C33R0q0363TDnrbmC0QP6UDvTphA",
        author: {
          name: "Elena G.",
          avatar: "https://lh3.googleusercontent.com/aida-public/AB6AXuArp81btOFNDxVDtn61krsojU5iJBINKUL0AvFUz0VXQsyzUzCBtxQNA5tKaZ7QUq0q4Ds_9YwMw5puXKimxRn8bdsvlqR2MD4Ni3ZC5zrEhPvBYtyPuH6ZXJMUaQt5cywl7Sths8qwmN4gM4fTPb_cZKEV-4a1ui8773LsT38JAn3MR04mIsXg9_Fb1na_nKq5ceo0zu_9PxejOG2LnucqvLnrmPcSfHix9_IdY4SpXVIXp-QSMCVbi6U5M1NVAotb7kx09VydYmU"
        }
      },
      {
        category: "OS",
        readTime: "5 MIN READ",
        date: "OCT 05, 2023",
        title: "How to Sustain Open Source Projects",
        desc: "The economics of maintainership and why most projects fail after the first year.",
        image: "https://lh3.googleusercontent.com/aida-public/AB6AXuCfaTWvoadeEt-K4mi5wB0sup4nFb7HHP7Dy7DVq1kvP2Exiydy4xGfSrQ2cRzNUCfEPpSuVrKg6B9NC-iCVhwq1z3QwwMjgqLz1j1SpCcnP-KtjHFqlH2UHFtkavKj4hY72itPNGPrzJyUzZd7Bi5EG8GIoB8kRObi27WLuoVevLMkcOmMeciY30OR4-RBd0wCSWgLwuk7CJEJHkfTLpI0iYz4m2hawbbBP-JTc9pH9YoyDyD7S1XneO0ppPNuOKbaQ5QTyaYKu6s",
        author: {
          name: "David K.",
          avatar: "https://lh3.googleusercontent.com/aida-public/AB6AXuDC56u8iwx3m4sseA6j3PDdnIXY4DU2qdiXHzW2l7ZvgmxWk7sOo1rjLwofreJ2WsD86x6yIVYnsyeA6x0x3supMC6Qf6wxjMGQcHPdD9IutU314hCq-SSe8kynppJIj3LI-OPXRYo-T_iQk7RB1QCDGCMTp0wVkdGMrBR5mYpLJaVhN0y4PLJ7_ztckZd1ubFh7qRBlyZlFTF-_8C4b70tMCadQTu0omj_J2JUve3cJ8XxRENuhDobR2lMTu_Xex52wklypi8mXeg"
        }
      }
    ]
  },
  events: {
    hero: {
      label: "Technical Series",
      titlePart1: "Core",
      titlePart2: "Iterations",
      description: "A sequence of technical events designed to bridge the gap between abstract theory and industrial application."
    },
    filters: ["All Protocols", "Workshops", "Hackathons", "Seminars"],
    items: [
      {
        _id: "CX-001",
        id: "CX-001",
        category: "Workshops",
        status: "Past",
        date: "2024-10-15T10:00:00Z",
        time: "10:00 AM - 04:00 PM",
        icon: "memory",
        title: "Algorithm Design 101",
        desc: "Master the fundamental structures and logical patterns required to build high-performance systems. Deep dive into big O notation and data structural integrity.",
        image: "https://lh3.googleusercontent.com/aida-public/AB6AXuBbFYLKFlX7ZDThH94rVSw1dAXYDjM1vY-TDZdnvRWYZXCvZr5aPFc7gx9_gDkSDmQzOpQzJt9Pig8898-pmdrrBrtF6bLQ_tWcci23p3rnCjdmlBgqU_xnoplrdldRwR2AAh-kaaATFULRufvDYu8eFczecryooUm4j1DMAliJJicCzX80yUND_NL0CMtKW91MAiVcbq6ULocsx6ifIqzVcUgVfegLW9OU4J7ZZgmXvsWAUvDrnZKCMvHSCxMhTIhqb654QJgi63U"
      },
      {
        _id: "CX-002",
        id: "CX-002",
        category: "Seminars",
        status: "Past",
        date: "2024-10-22T14:00:00Z",
        time: "02:00 PM - 08:00 PM",
        icon: "hub",
        title: "Web3 Architecture Summit",
        desc: "Exploring the decentralized frontier. A workshop focused on smart contract security, zero-knowledge proofs, and the future of distributed consensus mechanisms.",
        image: "https://lh3.googleusercontent.com/aida-public/AB6AXuBtouoB_yvh26LQOci0XLVGKYho04uuBtiFdRngFNaK7BV6H5R6Z1oq5f4y-zw_kPjwhBSN-zIgxMK0Sf9Uf-_epyH5ScS_H7xq-DK5C-aYcw_MYkXvYAp0Gs9uJPL2rj6xEii8r6YcGhLpnB2ME7rpCQhAIrDOVbOwUQZsLHu54Uv6-kp_13m1Rs02_6D9qTs2JJnWPaUw4B7T9mH5UDhIar0C0R8AFDqkCJJAFd4Psa3wifw5W_j50PPwH8tHn_HvxuGhKFp4i4s"
      },
      {
        _id: "CX-003",
        id: "CX-003",
        category: "Workshops",
        status: "Past",
        date: "2024-11-05T09:00:00Z",
        time: "09:00 AM - 05:00 PM",
        icon: "blur_on",
        title: "Quantum Computing 1.0",
        desc: "An introductory intensive on quantum gates, qubits, and Shor's algorithm. Understand how quantum advantage will redefine cryptography and optimization.",
        image: "https://lh3.googleusercontent.com/aida-public/AB6AXuDg-i7l5xB5eBYhCqLUvjalIwntRACo2-QVpMjILVn_x1aouQSk0FAD8Zj31wesbmIHfCslqqVBhSk5RHrmOl4ixFZmtNVqE-OlvFuBnAXgDC_XE7ZUOa9mZVyBkrUuxBVPJw_2TJR_Tf6Nb0EbcPckdq0aOg96SCZzQaQf1KCdLV8fAPXW1mwju2iQ-aXd-389-anHZMX0mDpjS-WZU11WvX-yCDF7TGYkjiWwfKdlG0Y6zFKEjQmyyXjoBwLZWcU3vleHXo5LFt4"
      }
    ]
  },
  team: {
    hero: {
      label: "The Collective",
      titlePart1: "Meet the",
      titlePart2: "Architects",
      description: "Engineers, designers, and visionaries building the next iteration of the digital landscape."
    },
    filters: ["All Members", "Engineering", "Design", "Operations"],
    members: [
      {
        id: "01",
        name: "Alex Rivera",
        role: "President & Founder",
        department: "Coordinator",
        image: "https://lh3.googleusercontent.com/aida-public/AB6AXuCun1Hw9WnvFJml7GYJV_RKy2k1stpMZA2_BF8cd762mMPe6px3NMAFoRD7Bmu_rtNarQ0ezuEjE33OUO4rrDEmUlwSsIPNmqQ9WEyKH4_GMeCYXNDhKk0A5iWCIgBK6mZGZegZ1_v8qP--E_a-KoCgnHzjoc-xFe5upfgqAFMx_7AYhiAgGhERfVnqtN1oIF6CwyywYOSaf0RA4Kepjl02b71P_iJY9XFnlLPOg3rJLvx3FvU-7dovRCISY3F81F5hIsoj3IKyLZ4",
        socials: [{ platform: "github" }, { platform: "linkedin" }]
      },
      {
        id: "02",
        name: "Sam Chen",
        role: "Lead Developer",
        department: "Team Leader",
        image: "https://lh3.googleusercontent.com/aida-public/AB6AXuBzjm8XUr5pY_xvWBq4Ws1d3f75LPgFKeKee5l32ciP96B0jfFLi2woh1Wz13hPX7IvW-snyZgIgz7T8eKxoZIGc5a6cjj5DsOo7STRTWjGpV9JaVHnG9HkbHwvSG2LY2AxiQgPHsmSXg1ZOwJdrtn60fOxWSnRas9iztjZz2kO55fYeeig533NRL2rh-2uiJvPRCwrPL7WHemH6YhoaevPLFCX0SnkCIqC7kqSk8RKbBMxCgsWfIMAvRQKuBgvLXis69wYZ3yAhNI",
        socials: [{ platform: "github" }, { platform: "portfolio" }]
      },
      {
        id: "03",
        name: "Jordan Smith",
        role: "UI/UX Designer",
        department: "Core Member",
        image: "https://lh3.googleusercontent.com/aida-public/AB6AXuBH8u5x5qOxB0OYGePXMjoEq3-Wy4aaYGk4s5qpPtep38Pmr-Q8LLFOkAvfx4CKmYYuBq4VWShzpSz62MCOz-e05tEh9NVuD-HdSbK6Qg-89vDLAZ8z_wWQOfTESlza55ouMPsKGG6UtwdVrfZM-qc0gblJeakTGrGC9KVYso-jF_Af6Uq7yZIbz0JSUY5Z8jmbCNN2gpI6IuaDkyytzrf0eZEObNV4B0MXP46AMP4dW8etI2LfGnGcm78r0vAjHxl3Y0W2B0eJwCM",
        socials: [{ platform: "portfolio" }, { platform: "instagram" }]
      },
      {
        id: "04",
        name: "Taylor Reed",
        role: "Full Stack Engineer",
        department: "Core Member",
        image: "https://lh3.googleusercontent.com/aida-public/AB6AXuBIRdLfTc3IPqmfMqzKuWmTlw5rwSHLOBb65eNfR1MH0CEeprvyjiPAHqn_Yx5qTiyDiXpqfIFWF9FIyVL1WSFE0tM9tRAlKJU98KV4Cry-gvON8l_Hi7FsyRQBrQq3vBAU3AdCUTx3BcoaKxvD1hc4tc4lxXwJuInKhScOzvG7lGiXDuPxRbImOYlXt2vZHfK4Kl5Rrof8_htnjGHO_bwLGTtwzqeMe_WYwf5UEkgaLrcKvFBnyannD9Y0E7vlKxgI4cDcut57v0A",
        socials: [{ platform: "github" }, { platform: "linkedin" }]
      },
      {
        id: "05",
        name: "Morgan Vane",
        role: "DevOps Lead",
        department: "Team Leader",
        image: "https://lh3.googleusercontent.com/aida-public/AB6AXuD3ZQHDzymNMtvh1DhVs0S8VuzgvTaC-FfzhzRq7kTMaHEvC4zbi-k9q12_R1ZErEkeSQr4jPuHkgTg1t-PxrD2uQ_nhFLZvHa6drJ_tp4JDButY8gOE4rnrRqqgITyfLkxJHNgwey1xDzzDankdFKNZWupBSEYmcg7FgZzjIoS5Nlw-EZijkWWgCsiuDDoTmujfXkYZZwnkeamezfFsSpEW4lHQW2iwwjbQFP5iBnsFxLAlTxO1g-5t6VdHZOKj0JsAPYD4qqmJqc",
        socials: [{ platform: "github" }, { platform: "twitter" }]
      },
      {
        id: "06",
        name: "Casey Lee",
        role: "Product Manager",
        department: "Member",
        image: "https://lh3.googleusercontent.com/aida-public/AB6AXuAfgWGRZ29UlOnUIB7An3gMqGrqVnbVzZ2FEPRN89wZ9D2uJgSZiYW7EFeBo2K4b6Db00PcDyc1oNW6jnZlRQn0RjWWLK-cumU7GVJwbyHMLOENQCLT4ytDUYMQ6u3BVZnCpPouGj-Jcw_YkhJKjXoX-HpXchYnEhO4tH9ByfOk4Rc3TDb7BfcR98c7TDA09L2dgMQE8RTHqF8Fvz1aU_pf1I__GehEhFMVbIlGzEkM--tp_dwcxdJzmgB5e2yF8QlRhx1wWjPY6eU",
        socials: [{ platform: "linkedin" }]
      }
    ],
    cta: {
      title: "Join the Collective",
      desc: "We are always looking for new minds to join our architectural journey.",
      btnText: "View Openings"
    }
  }
};
