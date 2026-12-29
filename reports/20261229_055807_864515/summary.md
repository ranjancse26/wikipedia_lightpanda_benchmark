# Wikipedia Lightpanda + Kasaro benchmark

Run: `2026-12-29T05:58:07.878512+00:00`
Pages: **100** (successful 98, failed 2)
HTTP requests/hops: **1059**

## Bandwidth and time totals (CDP estimates)

| Metric | Value |
|---|---:|
| Upload | 685,283 bytes (0.000685283 GB) |
| Download | 44,518,985 bytes (0.044518985 GB) |
| Total | 45,204,268 bytes (0.045204268 GB) |
| Elapsed time | 975.250 s |
| Sum of page times | 752.845 s |
| Sum of request durations | 825.504 s |
| Average page time | 7.528 s |
| Average request time | 0.780 s |

## Kasaro cost

Rate: **$0.30/GB**, where 1 GB = 1,000,000,000 bytes.

Variable proxy bandwidth only; excludes minimum top-up, credits, taxes, and Lightpanda/infrastructure charges.

Estimated cost from CDP bytes: **$0.0135612804**.
Estimated cost per successful page: **$0.0001383804**.
Estimated cost per 1,000 successful pages: **$0.1384**.

Actual invoice cost is not inferred from CDP. After Kasaro's reporting delay, export the run's uploaded/downloaded byte totals and rerun with `--report-only`.

## Measurement notes

- Upload bytes are estimates from the CDP request line, headers, and available POST data; HTTP/2 framing, TLS records, and connection overhead are not visible.
- Download bytes use `Network.loadingFinished.encodedDataLength` when available, with documented fallbacks for older Lightpanda/CDP implementations.
- Kasaro bills uploaded + downloaded upstream bytes, including encrypted TLS traffic; its console is authoritative.
- Fresh contexts and disabled cache are requested for a cold-load measurement. Definitive requestServedFromCache hits are excluded from network/cost totals; other cache flags are retained in request rows.

## Per-page results

| # | URL | Status | Requests | Upload bytes | Download bytes | Total bytes | Page seconds | Est. cost USD |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | https://en.wikipedia.org/wiki/Python_%28programming_language%29 | 200 | 10 | 6,725 | 476,894 | 483,619 | 8.375 | 0.0001450857 |
| 2 | https://en.wikipedia.org/wiki/Wikipedia | 200 | 10 | 6,534 | 685,447 | 691,981 | 4.547 | 0.0002075943 |
| 3 | https://en.wikipedia.org/wiki/World_Wide_Web | 200 | 10 | 6,533 | 431,065 | 437,598 | 4.094 | 0.0001312794 |
| 4 | https://en.wikipedia.org/wiki/Internet | 200 | 11 | 6,790 | 508,196 | 514,986 | 6.078 | 0.0001544958 |
| 5 | https://en.wikipedia.org/wiki/World_Wide_Web_Consortium | 200 | 10 | 6,628 | 386,576 | 393,204 | 3.953 | 0.0001179612 |
| 6 | https://en.wikipedia.org/wiki/Hypertext_Transfer_Protocol | 200 | 10 | 6,633 | 416,333 | 422,966 | 5.328 | 0.0001268898 |
| 7 | https://en.wikipedia.org/wiki/Uniform_Resource_Locator | 200 | 10 | 6,585 | 364,587 | 371,172 | 4.890 | 0.0001113516 |
| 8 | https://en.wikipedia.org/wiki/Web_browser | 200 | 10 | 6,545 | 389,398 | 395,943 | 3.938 | 0.0001187829 |
| 9 | https://en.wikipedia.org/wiki/Web_server | 200 | 10 | 6,541 | 408,285 | 414,826 | 4.078 | 0.0001244478 |
| 10 | https://en.wikipedia.org/wiki/Search_engine | 200 | 10 | 6,546 | 408,053 | 414,599 | 3.984 | 0.0001243797 |
| 11 | https://en.wikipedia.org/wiki/Web_scraping | 200 | 10 | 6,511 | 361,790 | 368,301 | 7.219 | 0.0001104903 |
| 12 | https://en.wikipedia.org/wiki/Web_crawler | 200 | 16 | 9,714 | 848,664 | 858,378 | 4.735 | 0.0002575134 |
| 13 | https://en.wikipedia.org/wiki/Headless_browser | 200 | 10 | 6,529 | 338,164 | 344,693 | 3.609 | 0.0001034079 |
| 14 | https://en.wikipedia.org/wiki/Google_Chrome | 200 | 10 | 6,528 | 554,069 | 560,597 | 3.672 | 0.0001681791 |
| 15 | https://en.wikipedia.org/wiki/Playwright | 200 | 10 | 6,501 | 360,489 | 366,990 | 3.687 | 0.0001100970 |
| 16 | https://en.wikipedia.org/wiki/Proxy_server | 200 | 10 | 6,521 | 370,254 | 376,775 | 5.047 | 0.0001130325 |
| 17 | https://en.wikipedia.org/wiki/Residential_proxy | 200 | 10 | 6,595 | 398,287 | 404,882 | 4.938 | 0.0001214646 |
| 18 | https://en.wikipedia.org/wiki/Bandwidth | 200 | 10 | 6,439 | 326,078 | 332,517 | 3.906 | 0.0000997551 |
| 19 | https://en.wikipedia.org/wiki/Data_compression | 200 | 10 | 6,555 | 423,016 | 429,571 | 3.859 | 0.0001288713 |
| 20 | https://en.wikipedia.org/wiki/Hypertext_Markup_Language | 200 | 10 | 6,605 | 440,818 | 447,423 | 4.250 | 0.0001342269 |
| 21 | https://en.wikipedia.org/wiki/Cascading_Style_Sheets | 200 | 10 | 6,589 | 427,572 | 434,161 | 9.391 | 0.0001302483 |
| 22 | https://en.wikipedia.org/wiki/JavaScript | 200 | 10 | 6,521 | 432,116 | 438,637 | 4.969 | 0.0001315911 |
| 23 | https://en.wikipedia.org/wiki/Document_Object_Model | 200 | 10 | 6,564 | 366,622 | 373,186 | 5.000 | 0.0001119558 |
| 24 | https://en.wikipedia.org/wiki/Representational_State_Transfer | - | 1 | 293 | 0 | 293 | 15.625 | 0.0000000879 |
| 25 | https://en.wikipedia.org/wiki/Application_programming_interface | 200 | 10 | 6,581 | 386,713 | 393,294 | 21.375 | 0.0001179882 |
| 26 | https://en.wikipedia.org/wiki/JSON | 200 | 10 | 6,448 | 393,946 | 400,394 | 14.750 | 0.0001201182 |
| 27 | https://en.wikipedia.org/wiki/Markdown | 200 | 10 | 6,455 | 370,173 | 376,628 | 13.329 | 0.0001129884 |
| 28 | https://en.wikipedia.org/wiki/Beautiful_Soup | 200 | 10 | 6,438 | 321,092 | 327,530 | 12.984 | 0.0000982590 |
| 29 | https://en.wikipedia.org/wiki/Python_Package_Index | 200 | 10 | 6,519 | 335,901 | 342,420 | 14.343 | 0.0001027260 |
| 30 | https://en.wikipedia.org/wiki/Virtual_environment | 200 | 10 | 6,501 | 327,339 | 333,840 | 13.359 | 0.0001001520 |
| 31 | https://en.wikipedia.org/wiki/Docker_%28software%29 | 200 | 10 | 6,564 | 376,847 | 383,411 | 8.797 | 0.0001150233 |
| 32 | https://en.wikipedia.org/wiki/FastAPI | 200 | 10 | 6,430 | 349,756 | 356,186 | 5.828 | 0.0001068558 |
| 33 | https://en.wikipedia.org/wiki/Uvicorn | 200 | 10 | 6,463 | 350,011 | 356,474 | 5.015 | 0.0001069422 |
| 34 | https://en.wikipedia.org/wiki/Asynchronous_I%2FO | 200 | 10 | 6,511 | 347,586 | 354,097 | 4.641 | 0.0001062291 |
| 35 | https://en.wikipedia.org/wiki/Concurrency_%28computer_science%29 | 200 | 10 | 6,671 | 375,804 | 382,475 | 4.968 | 0.0001147425 |
| 36 | https://en.wikipedia.org/wiki/Thread_%28computing%29 | 200 | 10 | 6,553 | 368,783 | 375,336 | 4.297 | 0.0001126008 |
| 37 | https://en.wikipedia.org/wiki/Network_packet | 200 | 10 | 6,455 | 337,578 | 344,033 | 4.593 | 0.0001032099 |
| 38 | https://en.wikipedia.org/wiki/Transmission_Control_Protocol | 200 | 10 | 6,619 | 435,854 | 442,473 | 4.719 | 0.0001327419 |
| 39 | https://en.wikipedia.org/wiki/Internet_Protocol | 200 | 10 | 6,508 | 364,646 | 371,154 | 4.766 | 0.0001113462 |
| 40 | https://en.wikipedia.org/wiki/Transport_Layer_Security | 200 | 16 | 9,874 | 988,712 | 998,586 | 6.422 | 0.0002995758 |
| 41 | https://en.wikipedia.org/wiki/Hypertext_Transfer_Protocol_Secure | 200 | 10 | 6,797 | 396,293 | 403,090 | 9.469 | 0.0001209270 |
| 42 | https://en.wikipedia.org/wiki/HTTP_cookie | 200 | 10 | 6,595 | 423,798 | 430,393 | 4.578 | 0.0001291179 |
| 43 | https://en.wikipedia.org/wiki/HTTP/2 | 200 | 10 | 6,505 | 377,518 | 384,023 | 4.375 | 0.0001152069 |
| 44 | https://en.wikipedia.org/wiki/Cache_%28computing%29 | 200 | 10 | 6,771 | 365,284 | 372,055 | 5.125 | 0.0001116165 |
| 45 | https://en.wikipedia.org/wiki/Content_delivery_network | 200 | 10 | 6,696 | 385,217 | 391,913 | 5.422 | 0.0001175739 |
| 46 | https://en.wikipedia.org/wiki/Domain_Name_System | 200 | 10 | 6,662 | 409,675 | 416,337 | 4.922 | 0.0001249011 |
| 47 | https://en.wikipedia.org/wiki/IP_address | 200 | 10 | 6,549 | 380,570 | 387,119 | 4.390 | 0.0001161357 |
| 48 | https://en.wikipedia.org/wiki/Router_%28computing%29 | 200 | 10 | 6,657 | 380,769 | 387,426 | 4.469 | 0.0001162278 |
| 49 | https://en.wikipedia.org/wiki/Firewall_%28computing%29 | 200 | 10 | 6,675 | 367,260 | 373,935 | 4.718 | 0.0001121805 |
| 50 | https://en.wikipedia.org/wiki/Virtual_private_network | 200 | 10 | 6,666 | 386,749 | 393,415 | 4.391 | 0.0001180245 |
| 51 | https://en.wikipedia.org/wiki/Cloud_computing | 200 | 10 | 6,522 | 416,040 | 422,562 | 16.016 | 0.0001267686 |
| 52 | https://en.wikipedia.org/wiki/Serverless_computing | 200 | 10 | 6,559 | 347,916 | 354,475 | 5.031 | 0.0001063425 |
| 53 | https://en.wikipedia.org/wiki/Graphical_user_interface | 200 | 10 | 6,603 | 379,150 | 385,753 | 4.735 | 0.0001157259 |
| 54 | https://en.wikipedia.org/wiki/Command-line_interface | 200 | 10 | 6,605 | 414,290 | 420,895 | 4.781 | 0.0001262685 |
| 55 | https://en.wikipedia.org/wiki/Operating_system | 200 | 10 | 6,563 | 425,181 | 431,744 | 5.015 | 0.0001295232 |
| 56 | https://en.wikipedia.org/wiki/Linux | 200 | 10 | 6,545 | 475,028 | 481,573 | 4.906 | 0.0001444719 |
| 57 | https://en.wikipedia.org/wiki/Unix | 200 | 10 | 6,441 | 398,897 | 405,338 | 5.875 | 0.0001216014 |
| 58 | https://en.wikipedia.org/wiki/macOS | 200 | 11 | 7,046 | 516,813 | 523,859 | 5.797 | 0.0001571577 |
| 59 | https://en.wikipedia.org/wiki/Microsoft_Windows | 200 | 10 | 6,582 | 456,675 | 463,257 | 4.875 | 0.0001389771 |
| 60 | https://en.wikipedia.org/wiki/Android_%28operating_system%29 | 200 | 10 | 6,699 | 669,777 | 676,476 | 5.484 | 0.0002029428 |
| 61 | https://en.wikipedia.org/wiki/iOS | 200 | 11 | 6,948 | 476,442 | 483,390 | 7.922 | 0.0001450170 |
| 62 | https://en.wikipedia.org/wiki/Central_processing_unit | 200 | 10 | 6,562 | 437,351 | 443,913 | 3.890 | 0.0001331739 |
| 63 | https://en.wikipedia.org/wiki/Random-access_memory | 200 | 16 | 9,793 | 899,144 | 908,937 | 4.672 | 0.0002726811 |
| 64 | https://en.wikipedia.org/wiki/Read-only_memory | 200 | 10 | 6,558 | 400,669 | 407,227 | 3.907 | 0.0001221681 |
| 65 | https://en.wikipedia.org/wiki/Solid-state_drive | 200 | 10 | 6,560 | 469,210 | 475,770 | 3.968 | 0.0001427310 |
| 66 | https://en.wikipedia.org/wiki/Hard_disk_drive | 200 | 10 | 6,507 | 493,363 | 499,870 | 3.922 | 0.0001499610 |
| 67 | https://en.wikipedia.org/wiki/Computer_network | 200 | 10 | 6,510 | 445,312 | 451,822 | 3.781 | 0.0001355466 |
| 68 | https://en.wikipedia.org/wiki/Local_area_network | 200 | 10 | 6,517 | 375,903 | 382,420 | 4.204 | 0.0001147260 |
| 69 | https://en.wikipedia.org/wiki/Wide_area_network | 200 | 10 | 6,508 | 355,068 | 361,576 | 3.985 | 0.0001084728 |
| 70 | https://en.wikipedia.org/wiki/Wireless_network | 200 | 10 | 6,499 | 367,071 | 373,570 | 3.922 | 0.0001120710 |
| 71 | https://en.wikipedia.org/wiki/Bluetooth | 200 | 10 | 6,468 | 459,225 | 465,693 | 8.390 | 0.0001397079 |
| 72 | https://en.wikipedia.org/wiki/Wi-Fi | 200 | 10 | 6,432 | 468,783 | 475,215 | 4.391 | 0.0001425645 |
| 73 | https://en.wikipedia.org/wiki/Ethernet | 200 | 10 | 6,459 | 406,979 | 413,438 | 4.641 | 0.0001240314 |
| 74 | https://en.wikipedia.org/wiki/Fiber-optic_communication | 200 | 10 | 6,612 | 427,409 | 434,021 | 4.235 | 0.0001302063 |
| 75 | https://en.wikipedia.org/wiki/Satellite_internet | 200 | 10 | 6,610 | 400,254 | 406,864 | 4.875 | 0.0001220592 |
| 76 | https://en.wikipedia.org/wiki/Mobile_network | 200 | 16 | 9,768 | 855,821 | 865,589 | 5.110 | 0.0002596767 |
| 77 | https://en.wikipedia.org/wiki/5G | 200 | 10 | 6,405 | 426,305 | 432,710 | 4.812 | 0.0001298130 |
| 78 | https://en.wikipedia.org/wiki/Artificial_intelligence | 200 | 10 | 6,615 | 685,674 | 692,289 | 15.656 | 0.0002076867 |
| 79 | https://en.wikipedia.org/wiki/Machine_learning | 200 | 16 | 9,785 | 983,733 | 993,518 | 10.094 | 0.0002980554 |
| 80 | https://en.wikipedia.org/wiki/Deep_learning | 200 | 16 | 9,740 | 1,004,745 | 1,014,485 | 9.391 | 0.0003043455 |
| 81 | https://en.wikipedia.org/wiki/Natural_language_processing | 200 | 16 | 9,989 | 508,591 | 518,580 | 16.656 | 0.0001555740 |
| 82 | https://en.wikipedia.org/wiki/Large_language_model | 200 | 17 | 10,247 | 674,927 | 685,174 | 27.375 | 0.0002055522 |
| 83 | https://en.wikipedia.org/wiki/Retrieval-augmented_generation | 200 | 10 | 6,689 | 364,614 | 371,303 | 11.204 | 0.0001113909 |
| 84 | https://en.wikipedia.org/wiki/Data_science | 200 | 10 | 6,548 | 367,413 | 373,961 | 11.297 | 0.0001121883 |
| 85 | https://en.wikipedia.org/wiki/Database | 200 | 11 | 6,875 | 475,744 | 482,619 | 12.859 | 0.0001447857 |
| 86 | https://en.wikipedia.org/wiki/Structured_Query_Language | 200 | 17 | 10,146 | 575,772 | 585,918 | 14.891 | 0.0001757754 |
| 87 | https://en.wikipedia.org/wiki/NoSQL | 200 | 10 | 6,498 | 367,504 | 374,002 | 16.125 | 0.0001122006 |
| 88 | https://en.wikipedia.org/wiki/Data_visualization | 200 | 11 | 7,041 | 466,308 | 473,349 | 12.469 | 0.0001420047 |
| 89 | https://en.wikipedia.org/wiki/Algorithm | 200 | 17 | 10,100 | 579,605 | 589,705 | 15.109 | 0.0001769115 |
| 90 | https://en.wikipedia.org/wiki/Data_structure | 200 | 10 | 6,545 | 359,261 | 365,806 | 15.656 | 0.0001097418 |
| 91 | https://en.wikipedia.org/wiki/Computer_program | 200 | 10 | 6,565 | 439,991 | 446,556 | 7.781 | 0.0001339668 |
| 92 | https://en.wikipedia.org/wiki/Software_development | 200 | 10 | 6,620 | 385,688 | 392,308 | 4.641 | 0.0001176924 |
| 93 | https://en.wikipedia.org/wiki/Open-source_software | 200 | 10 | 6,715 | 435,264 | 441,979 | 4.500 | 0.0001325937 |
| 94 | https://en.wikipedia.org/wiki/Free_and_open-source_software | 200 | 10 | 6,796 | 441,429 | 448,225 | 4.578 | 0.0001344675 |
| 95 | https://en.wikipedia.org/wiki/Git | 200 | 10 | 6,527 | 411,431 | 417,958 | 4.828 | 0.0001253874 |
| 96 | https://en.wikipedia.org/wiki/GitHub | 200 | 10 | 6,491 | 431,016 | 437,507 | 4.406 | 0.0001312521 |
| 97 | https://en.wikipedia.org/wiki/Version_control | 200 | 10 | 6,575 | 374,990 | 381,565 | 12.344 | 0.0001144695 |
| 98 | https://en.wikipedia.org/wiki/Continuous_integration | 200 | 10 | 6,561 | 358,494 | 365,055 | 12.406 | 0.0001095165 |
| 99 | https://en.wikipedia.org/wiki/Continuous_delivery | 200 | 10 | 6,534 | 357,075 | 363,609 | 31.454 | 0.0001090827 |
| 100 | https://en.wikipedia.org/wiki/DevOps | 200 | 10 | 6,512 | 378,993 | 385,505 | 8.766 | 0.0001156515 |

Detailed per-HTTP-request data: `requests.csv`, `requests.jsonl`, and `report.json`.
Human-readable console/file log: `run.log`.
