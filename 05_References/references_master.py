

from __future__ import annotations
import csv
import os
from typing import Dict, List

REFERENCES: List[Dict] = [
    {
        "id": 1,
        "bib_key": "Tellman2021Nature",
        "authors_list": ["Tellman, B.", "Sullivan, J. A.", "Kuhn, C.", "Kettner, A. J.", "Doyle, C. S.", "Brakenridge, G. R.", "Erickson, T. A.", "Slayback, D. A."],
        "authors_nature": "Tellman, B. et al.",
        "first_author_surname": "Tellman",
        "title": "Satellite imaging reveals increased proportion of population exposed to floods",
        "journal": "Nature",
        "tier": "Nature正刊",
        "year": 2021,
        "volume": "596",
        "pages": "80-86",
        "doi": "10.1038/s41586-021-03695-w",
        "pillar": "Urban Climate Hazards & Exposure",
        "core_method": "Daily satellite flood inundation mapping across 913 global events (2000-2018)",
        "limitation": "Static population exposure accounting without infrastructure cascade or recovery dynamics"
    },
    {
        "id": 2,
        "bib_key": "Rentschler2023Nature",
        "authors_list": ["Rentschler, J.", "Avner, P.", "Marconcini, M.", "Su, R.", "Strano, E.", "Vousdoukas, M.", "Hallegatte, S."],
        "authors_nature": "Rentschler, J. et al.",
        "first_author_surname": "Rentschler",
        "title": "Global evidence of rapid urban growth in flood zones since 1985",
        "journal": "Nature",
        "tier": "Nature正刊",
        "year": 2023,
        "volume": "622",
        "pages": "87-92",
        "doi": "10.1038/s41586-023-06468-9",
        "pillar": "Urban Climate Hazards & Exposure",
        "core_method": "Global settlement footprint vs high-resolution flood hazard time series (1985-2015)",
        "limitation": "Quantifies spatial encroachment into floodplains but omits network-mediated service failure"
    },
    {
        "id": 3,
        "bib_key": "Ohenhen2024Nature",
        "authors_list": ["Ohenhen, L. O.", "Shirzaei, M.", "Ojha, C.", "Sherpa, S. F.", "Nicholls, R. J."],
        "authors_nature": "Ohenhen, L. O., Shirzaei, M., Ojha, C., Sherpa, S. F. & Nicholls, R. J.",
        "first_author_surname": "Ohenhen",
        "title": "Disappearing cities on US coasts",
        "journal": "Nature",
        "tier": "Nature正刊",
        "year": 2024,
        "volume": "627",
        "pages": "108-115",
        "doi": "10.1038/s41586-024-07038-3",
        "pillar": "Urban Climate Hazards & Exposure",
        "core_method": "InSAR vertical land motion coupled with sea-level rise inundation projections across 32 US coastal cities",
        "limitation": "Focuses on physical inundation footprints rather than coupled utility-mobility functional recovery"
    },
    {
        "id": 4,
        "bib_key": "Manoli2019Nature",
        "authors_list": ["Manoli, G.", "Fatichi, S.", "Schläpfer, M.", "Yu, K.", "Crowther, T. W.", "Meili, N.", "Burlando, P.", "Katul, G. G.", "Bou-Zeid, E."],
        "authors_nature": "Manoli, G. et al.",
        "first_author_surname": "Manoli",
        "title": "Magnitude of urban heat islands largely explained by climate and population",
        "journal": "Nature",
        "tier": "Nature正刊",
        "year": 2019,
        "volume": "573",
        "pages": "55-60",
        "doi": "10.1038/s41586-019-1512-9",
        "pillar": "Urban Climate Hazards & Exposure",
        "core_method": "Coarse-grained surface energy balance model across global cities",
        "limitation": "Steady-state thermal scaling without dynamic coupling to grid derating or flood-heat compounding"
    },
    {
        "id": 5,
        "bib_key": "Zscheischler2018NCC",
        "authors_list": ["Zscheischler, J.", "Westra, S.", "van den Hurk, B. J. J. M.", "Seneviratne, S. I.", "Ward, P. J.", "Pitman, A.", "AghaKouchak, A.", "Bresch, D. N.", "Leonard, M.", "Wahl, T.", "Zhang, X."],
        "authors_nature": "Zscheischler, J. et al.",
        "first_author_surname": "Zscheischler",
        "title": "Future climate risk from compound events",
        "journal": "Nature Climate Change",
        "tier": "Nature冠名子刊",
        "year": 2018,
        "volume": "8",
        "pages": "469-477",
        "doi": "10.1038/s41558-018-0156-3",
        "pillar": "Urban Climate Hazards & Exposure",
        "core_method": "Multivariate statistical dependence and physical driver framework for compound hazards",
        "limitation": "Hazard-centric conceptualization lacking explicit multi-layer urban infrastructure state equations"
    },
    {
        "id": 6,
        "bib_key": "Perera2020NatEnergy",
        "authors_list": ["Perera, A. T. D.", "Nik, V. M.", "Chen, D.", "Scartezzini, J.-L.", "Hong, T."],
        "authors_nature": "Perera, A. T. D., Nik, V. M., Chen, D., Scartezzini, J.-L. & Hong, T.",
        "first_author_surname": "Perera",
        "title": "Quantifying the impacts of climate change and extreme climate events on energy systems",
        "journal": "Nature Energy",
        "tier": "Nature冠名子刊",
        "year": 2020,
        "volume": "5",
        "pages": "150-159",
        "doi": "10.1038/s41560-020-0558-0",
        "pillar": "Urban Climate Hazards & Exposure",
        "core_method": "Stochastic energy system optimization under future extreme climate scenarios",
        "limitation": "Treats power grids in isolation from urban transit rerouting and blue-green ecological buffers"
    },
    {
        "id": 7,
        "bib_key": "Miranda2023NatSust",
        "authors_list": ["Miranda, N. D.", "Lizana, J.", "Sparrow, S. N.", "Zachau-Walker, M.", "Watson, P. A. G.", "Wallom, D. C. H.", "Khosla, R.", "McCulloch, M."],
        "authors_nature": "Miranda, N. D. et al.",
        "first_author_surname": "Miranda",
        "title": "Change in cooling degree days with global mean temperature rise increasing from 1.5 °C to 2.0 °C",
        "journal": "Nature Sustainability",
        "tier": "Nature冠名子刊",
        "year": 2023,
        "volume": "6",
        "pages": "1326-1330",
        "doi": "10.1038/s41893-023-01155-z",
        "pillar": "Urban Climate Hazards & Exposure",
        "core_method": "High-resolution climate ensemble projections of global cooling degree days",
        "limitation": "Quantifies thermal demand growth without modeling cascading lifeline saturation"
    },
    {
        "id": 8,
        "bib_key": "Hallegatte2013NCC",
        "authors_list": ["Hallegatte, S.", "Green, C.", "Nicholls, R. J.", "Corfee-Morlot, J."],
        "authors_nature": "Hallegatte, S., Green, C., Nicholls, R. J. & Corfee-Morlot, J.",
        "first_author_surname": "Hallegatte",
        "title": "Future flood losses in major coastal cities",
        "journal": "Nature Climate Change",
        "tier": "Nature冠名子刊",
        "year": 2013,
        "volume": "3",
        "pages": "802-806",
        "doi": "10.1038/nclimate1979",
        "pillar": "Urban Climate Hazards & Exposure",
        "core_method": "Economic loss modeling across 136 coastal megacities under sea-level rise and subsidence",
        "limitation": "Aggregate annual damage accounting rather than post-shock dynamic recovery trajectories"
    },
    {
        "id": 9,
        "bib_key": "Jongman2014NCC",
        "authors_list": ["Jongman, B.", "Hochrainer-Stigler, S.", "Feyen, L.", "Aerts, J. C. J. H.", "Mechler, R.", "Botzen, W. J. W.", "Bouwer, L. M.", "Pflug, G.", "Rojas, R.", "Ward, P. J."],
        "authors_nature": "Jongman, B. et al.",
        "first_author_surname": "Jongman",
        "title": "Increasing stress on disaster-risk finance due to large floods",
        "journal": "Nature Climate Change",
        "tier": "Nature冠名子刊",
        "year": 2014,
        "volume": "4",
        "pages": "264-268",
        "doi": "10.1038/nclimate2124",
        "pillar": "Urban Climate Hazards & Exposure",
        "core_method": "Hydrological-economic copula risk modeling of correlated basin-wide flood losses",
        "limitation": "Financial pooling perspective without intra-urban accessibility or infrastructure control"
    },
    {
        "id": 10,
        "bib_key": "Wannewitz2024NatCities",
        "authors_list": ["Wannewitz, M.", "Ajibade, I.", "Mach, K. J.", "Magnan, A.", "Petzold, J.", "Reckien, D.", "Ulibarri, N.", "Agopian, A.", "Chalastani, V. I.", "Hawxwell, T."],
        "authors_nature": "Wannewitz, M. et al.",
        "first_author_surname": "Wannewitz",
        "title": "Progress and gaps in climate change adaptation in coastal cities across the globe",
        "journal": "Nature Cities",
        "tier": "Nature冠名子刊",
        "year": 2024,
        "volume": "1",
        "pages": "610-619",
        "doi": "10.1038/s44284-024-00106-9",
        "pillar": "Urban Climate Hazards & Exposure",
        "core_method": "Global synthesis of documented urban adaptation plans across 199 coastal cities",
        "limitation": "Qualitative policy inventory lacking quantitative dynamical testing of green-grey interventions"
    },
    {
        "id": 11,
        "bib_key": "Bettencourt2010Nature",
        "authors_list": ["Bettencourt, L. M. A.", "West, G. B."],
        "authors_nature": "Bettencourt, L. & West, G.",
        "first_author_surname": "Bettencourt",
        "title": "A unified theory of urban living",
        "journal": "Nature",
        "tier": "Nature正刊",
        "year": 2010,
        "volume": "467",
        "pages": "912-913",
        "doi": "10.1038/467912a",
        "pillar": "Urban Scaling & Network Physics",
        "core_method": "Power-law scaling framework linking urban population, infrastructure economy and innovation",
        "limitation": "Equilibrium scaling perspective without shock-induced bifurcation or hysteresis"
    },
    {
        "id": 12,
        "bib_key": "Verbavatz2020Nature",
        "authors_list": ["Verbavatz, V.", "Barthelemy, M."],
        "authors_nature": "Verbavatz, V. & Barthelemy, M.",
        "first_author_surname": "Verbavatz",
        "title": "The growth equation of cities",
        "journal": "Nature",
        "tier": "Nature正刊",
        "year": 2020,
        "volume": "587",
        "pages": "397-401",
        "doi": "10.1038/s41586-020-2900-x",
        "pillar": "Urban Scaling & Network Physics",
        "core_method": "Stochastic differential equation for inter-urban migration and population growth fluctuations",
        "limitation": "Macroscopic city-size dynamics without intra-urban lifeline topology"
    },
    {
        "id": 13,
        "bib_key": "Frolking2024NatCities",
        "authors_list": ["Frolking, S.", "Mahtta, R.", "Milliman, C.", "Esch, T.", "Seto, K. C."],
        "authors_nature": "Frolking, S., Mahtta, R., Milliman, C., Esch, T. & Seto, K. C.",
        "first_author_surname": "Frolking",
        "title": "Global urban structural growth shows a profound shift from spreading out to building up",
        "journal": "Nature Cities",
        "tier": "Nature冠名子刊",
        "year": 2024,
        "volume": "1",
        "pages": "555-566",
        "doi": "10.1038/s44284-024-00100-1",
        "pillar": "Urban Scaling & Network Physics",
        "core_method": "3D satellite scatterometer + built-up footprint classification of 1,550+ global cities",
        "limitation": "Documents morphological densification without evaluating higher-order corridor co-exposure risk"
    },
    {
        "id": 14,
        "bib_key": "Buldyrev2010Nature",
        "authors_list": ["Buldyrev, S. V.", "Parshani, R.", "Paul, G.", "Stanley, H. E.", "Havlin, S."],
        "authors_nature": "Buldyrev, S. V., Parshani, R., Paul, G., Stanley, H. E. & Havlin, S.",
        "first_author_surname": "Buldyrev",
        "title": "Catastrophic cascade of failures in interdependent networks",
        "journal": "Nature",
        "tier": "Nature正刊",
        "year": 2010,
        "volume": "464",
        "pages": "1025-1028",
        "doi": "10.1038/nature08932",
        "pillar": "Urban Scaling & Network Physics",
        "core_method": "Analytical percolation theory for two coupled networks with 1-to-1 dependency links",
        "limitation": "Pairwise static percolation lacking ecological buffering, human mobility adaptation, and control"
    },
    {
        "id": 15,
        "bib_key": "Bashan2013NatPhys",
        "authors_list": ["Bashan, A.", "Berezin, Y.", "Buldyrev, S. V.", "Havlin, S."],
        "authors_nature": "Bashan, A., Berezin, Y., Buldyrev, S. V. & Havlin, S.",
        "first_author_surname": "Bashan",
        "title": "The extreme vulnerability of interdependent spatially embedded networks",
        "journal": "Nature Physics",
        "tier": "Nature冠名子刊",
        "year": 2013,
        "volume": "9",
        "pages": "667-672",
        "doi": "10.1038/nphys2727",
        "pillar": "Urban Scaling & Network Physics",
        "core_method": "Percolation on 2D spatially embedded interdependent lattices",
        "limitation": "Purely binary failure states without continuous nonlinear recovery or socio-spatial inequality"
    },
    {
        "id": 16,
        "bib_key": "Danziger2019NatPhys",
        "authors_list": ["Danziger, M. M.", "Bonamassa, I.", "Boccaletti, S.", "Havlin, S."],
        "authors_nature": "Danziger, M. M., Bonamassa, I., Boccaletti, S. & Havlin, S.",
        "first_author_surname": "Danziger",
        "title": "Dynamic interdependence and competition in multilayer networks",
        "journal": "Nature Physics",
        "tier": "Nature冠名子刊",
        "year": 2019,
        "volume": "15",
        "pages": "178-185",
        "doi": "10.1038/s41567-018-0343-1",
        "pillar": "Urban Scaling & Network Physics",
        "core_method": "Coupled oscillator synchronization and multilayer dynamic dependency hysteresis",
        "limitation": "Abstract synchronization physics not grounded in urban mobility flows or NbS buffering"
    },
    {
        "id": 17,
        "bib_key": "Gao2016Nature",
        "authors_list": ["Gao, J.", "Barzel, B.", "Barabási, A.-L."],
        "authors_nature": "Gao, J., Barzel, B. & Barabási, A.-L.",
        "first_author_surname": "Gao",
        "title": "Universal resilience patterns in complex networks",
        "journal": "Nature",
        "tier": "Nature正刊",
        "year": 2016,
        "volume": "530",
        "pages": "307-312",
        "doi": "10.1038/nature16948",
        "pillar": "Urban Scaling & Network Physics",
        "core_method": "1D spectral dimension reduction (beta_eff) of N-dimensional pairwise network ODEs",
        "limitation": "Restricted to pairwise (dyadic) edges and single-domain nodes; cannot capture multi-node corridor co-exposure"
    },
    {
        "id": 18,
        "bib_key": "Artime2024NatRevPhys",
        "authors_list": ["Artime, O.", "Grassia, M.", "De Domenico, M.", "Gleeson, J. P.", "Makse, H. A.", "Mangioni, G.", "Perc, M.", "Radicchi, F."],
        "authors_nature": "Artime, O. et al.",
        "first_author_surname": "Artime",
        "title": "Robustness and resilience of complex networks",
        "journal": "Nature Reviews Physics",
        "tier": "Nature冠名子刊",
        "year": 2024,
        "volume": "6",
        "pages": "114-131",
        "doi": "10.1038/s42254-023-00676-y",
        "pillar": "Urban Scaling & Network Physics",
        "core_method": "Comprehensive synthesis of structural robustness and dynamical resilience across complex networks",
        "limitation": "Identifies higher-order socio-technical coupling and equitable control as open frontiers"
    },
    {
        "id": 19,
        "bib_key": "Battiston2021NatPhys",
        "authors_list": ["Battiston, F.", "Amico, E.", "Barrat, A.", "Bianconi, G.", "Ferraz de Arruda, G.", "Franceschiello, B.", "Iacopini, I.", "Kéfi, S.", "Latora, V.", "Moreno, Y.", "Murray, M. M.", "Peixoto, T. P.", "Vaccarino, F.", "Petri, G."],
        "authors_nature": "Battiston, F. et al.",
        "first_author_surname": "Battiston",
        "title": "The physics of higher-order interactions in complex systems",
        "journal": "Nature Physics",
        "tier": "Nature冠名子刊",
        "year": 2021,
        "volume": "17",
        "pages": "1093-1098",
        "doi": "10.1038/s41567-021-01371-4",
        "pillar": "Urban Scaling & Network Physics",
        "core_method": "Hypergraph and simplicial complex formalism for multi-body nonlinear interactions",
        "limitation": "Physical theory not yet translated into urban climate resilience and infrastructure control"
    },
    {
        "id": 20,
        "bib_key": "Xu2023NatCommun",
        "authors_list": ["Xu, Z.", "Chopra, S. S."],
        "authors_nature": "Xu, Z. & Chopra, S. S.",
        "first_author_surname": "Xu",
        "title": "Interconnectedness enhances network resilience of multimodal public transportation systems for Safe-to-Fail urban mobility",
        "journal": "Nature Communications",
        "tier": "Nature冠名子刊",
        "year": 2023,
        "volume": "14",
        "pages": "4291",
        "doi": "10.1038/s41467-023-39999-w",
        "pillar": "Urban Scaling & Network Physics",
        "core_method": "Multimodal transit percolation simulation for Safe-to-Fail urban mobility",
        "limitation": "Assumes interconnectedness monotonically helps resilience without modeling shared-corridor overload or hysteresis"
    },
    {
        "id": 21,
        "bib_key": "Tran2024NatCities",
        "authors_list": ["Tran, V. N.", "Ivanov, V. Y.", "Xu, D.", "Kim, J."],
        "authors_nature": "Tran, V. N. et al.",
        "first_author_surname": "Tran",
        "title": "Connectivity in urbanscapes can cause unintended flood impacts from stormwater systems",
        "journal": "Nature Cities",
        "tier": "Nature冠名子刊",
        "year": 2024,
        "volume": "1",
        "pages": "654-664",
        "doi": "10.1038/s44284-024-00116-7",
        "pillar": "Urban Scaling & Network Physics",
        "core_method": "Hydrodynamic stormwater network modeling showing downstream flood amplification via connectivity",
        "limitation": "Focuses on drainage hydraulics without mobility feedback or general bifurcation analysis"
    },
    {
        "id": 22,
        "bib_key": "Alessandretti2020Nature",
        "authors_list": ["Alessandretti, L.", "Aslak, U.", "Lehmann, S."],
        "authors_nature": "Alessandretti, L., Aslak, U. & Lehmann, S.",
        "first_author_surname": "Alessandretti",
        "title": "The scales of human mobility",
        "journal": "Nature",
        "tier": "Nature正刊",
        "year": 2020,
        "volume": "587",
        "pages": "402-407",
        "doi": "10.1038/s41586-020-2909-1",
        "pillar": "Human Mobility & Accessibility",
        "core_method": "Nested hierarchical spatial container model validated on global GPS trajectories",
        "limitation": "Baseline mobility law under normal conditions rather than acute infrastructure shocks"
    },
    {
        "id": 23,
        "bib_key": "Schlapfer2021Nature",
        "authors_list": ["Schläpfer, M.", "Dong, L.", "O'Keeffe, K.", "Santi, P.", "Szell, M.", "Salat, H.", "Anklesaria, S.", "Vazifeh, M.", "Ratti, C.", "West, G. B."],
        "authors_nature": "Schläpfer, M. et al.",
        "first_author_surname": "Schläpfer",
        "title": "The universal visitation law of human mobility",
        "journal": "Nature",
        "tier": "Nature正刊",
        "year": 2021,
        "volume": "593",
        "pages": "522-527",
        "doi": "10.1038/s41586-021-03480-9",
        "pillar": "Human Mobility & Accessibility",
        "core_method": "Inverse-square distance-frequency visitation scaling law across global metropolitan areas",
        "limitation": "Steady-state visitation law without dynamic detour overload during lifeline degradation"
    },
    {
        "id": 24,
        "bib_key": "Bassolas2019NatCommun",
        "authors_list": ["Bassolas, A.", "Barbosa, H.", "Dickinson, B.", "Dotiwalla, X.", "Eastham, P.", "Gallotti, R.", "Ghoshal, G.", "Gipson, B.", "Hazarie, S. A.", "Kautz, H. A.", "Kucuktunc, O.", "Lieber, A.", "Sadilek, A.", "Ramasco, J. J."],
        "authors_nature": "Bassolas, A. et al.",
        "first_author_surname": "Bassolas",
        "title": "Hierarchical organization of urban mobility and its connection with city livability",
        "journal": "Nature Communications",
        "tier": "Nature冠名子刊",
        "year": 2019,
        "volume": "10",
        "pages": "4817",
        "doi": "10.1038/s41467-019-12809-y",
        "pillar": "Human Mobility & Accessibility",
        "core_method": "Hierarchical mobility hotspot decomposition across 300 global cities",
        "limitation": "Static structural taxonomy without disaster shock simulation"
    },
    {
        "id": 25,
        "bib_key": "Rutherford2024NatCities",
        "authors_list": ["Rutherford, A.", "Cebrian, M.", "Rahwan, I."],
        "authors_nature": "Rutherford, A. et al.",
        "first_author_surname": "Rutherford",
        "title": "Network constraints on worker mobility",
        "journal": "Nature Cities",
        "tier": "Nature冠名子刊",
        "year": 2024,
        "volume": "1",
        "pages": "94-104",
        "doi": "10.1038/s44284-023-00009-1",
        "pillar": "Human Mobility & Accessibility",
        "core_method": "Spatial network bottleneck analysis of urban labor accessibility",
        "limitation": "Focuses on structural labor friction rather than extreme climate shock dynamics"
    },
    {
        "id": 26,
        "bib_key": "Saberi2020NatCommun",
        "authors_list": ["Saberi, M.", "Hamedmoghadam, H.", "Ashfaq, M.", "Hosseini, S. A.", "Gu, Z.", "Shafiei, S.", "Nair, D. J.", "Dixit, V.", "Gardner, L.", "Waller, S. T.", "González, M. C."],
        "authors_nature": "Saberi, M. et al.",
        "first_author_surname": "Saberi",
        "title": "A simple contagion process describes spreading of traffic jams in urban networks",
        "journal": "Nature Communications",
        "tier": "Nature冠名子刊",
        "year": 2020,
        "volume": "11",
        "pages": "1616",
        "doi": "10.1038/s41467-020-15353-2",
        "pillar": "Human Mobility & Accessibility",
        "core_method": "SIR-type epidemic contagion modeling of urban congestion propagation",
        "limitation": "Models road congestion spreading without physical utility coupling or NbS buffers"
    },
    {
        "id": 27,
        "bib_key": "Rajput2024NatCities",
        "authors_list": ["Rajput, A. A.", "Liu, C.", "Liu, Z.", "Mostafavi, A."],
        "authors_nature": "Rajput, A. A., Liu, C., Liu, Z. & Mostafavi, A.",
        "first_author_surname": "Rajput",
        "title": "Human-centric characterization of life activity flood exposure shifts focus from places to people",
        "journal": "Nature Cities",
        "tier": "Nature冠名子刊",
        "year": 2024,
        "volume": "1",
        "pages": "264-274",
        "doi": "10.1038/s44284-024-00043-7",
        "pillar": "Human Mobility & Accessibility",
        "core_method": "Activity-based human flood exposure assessment using mobility traces",
        "limitation": "Empirical exposure metric without predictive bifurcation or optimal recovery control"
    },
    {
        "id": 28,
        "bib_key": "Yabe2025NHB",
        "authors_list": ["Yabe, T.", "García Bulle Bueno, B.", "Frank, M. R.", "Pentland, A.", "Moro, E."],
        "authors_nature": "Yabe, T., García Bulle Bueno, B., Frank, M. R., Pentland, A. & Moro, E.",
        "first_author_surname": "Yabe",
        "title": "Behaviour-based dependency networks between places shape urban economic resilience",
        "journal": "Nature Human Behaviour",
        "tier": "Nature冠名子刊",
        "year": 2025,
        "volume": "9",
        "pages": "496-506",
        "doi": "10.1038/s41562-024-02072-7",
        "pillar": "Human Mobility & Accessibility",
        "core_method": "Empirical behavioral dependency network reconstruction from mobile GPS visitation co-occurrences",
        "limitation": "Captures economic co-visitation shocks without physical lifeline physics or green-grey coupling"
    },
    {
        "id": 29,
        "bib_key": "Abbiasov2024NHB",
        "authors_list": ["Abbiasov, T.", "Heine, C.", "Sabouri, S.", "Salazar-Miranda, A.", "Santi, P.", "Glaeser, E.", "Ratti, C."],
        "authors_nature": "Abbiasov, T. et al.",
        "first_author_surname": "Abbiasov",
        "title": "The 15-minute city quantified using human mobility data",
        "journal": "Nature Human Behaviour",
        "tier": "Nature冠名子刊",
        "year": 2024,
        "volume": "8",
        "pages": "445-455",
        "doi": "10.1038/s41562-023-01770-y",
        "pillar": "Human Mobility & Accessibility",
        "core_method": "Nationwide mobile telemetry quantification of 15-minute local amenity usage and segregation",
        "limitation": "Evaluates baseline 15-minute accessibility rather than post-disaster resilience and equity collapse"
    },
    {
        "id": 30,
        "bib_key": "Elmqvist2019NatSust",
        "authors_list": ["Elmqvist, T.", "Andersson, E.", "Frantzeskaki, N.", "McPhearson, T.", "Olsson, P.", "Gaffney, O.", "Takeuchi, K.", "Folke, C."],
        "authors_nature": "Elmqvist, T. et al.",
        "first_author_surname": "Elmqvist",
        "title": "Sustainability and resilience for transformation in the urban century",
        "journal": "Nature Sustainability",
        "tier": "Nature冠名子刊",
        "year": 2019,
        "volume": "2",
        "pages": "267-273",
        "doi": "10.1038/s41893-019-0250-1",
        "pillar": "Social-Ecological-Technological & NbS",
        "core_method": "Conceptual SETS framework bridging urban resilience and transformative sustainability",
        "limitation": "Qualitative conceptual synthesis without coupled differential equations or analytical thresholds"
    },
    {
        "id": 31,
        "bib_key": "Keeler2019NatSust",
        "authors_list": ["Keeler, B. L.", "Hamel, P.", "McPhearson, T.", "Hamann, M. H.", "Donahue, M. L.", "Meza Prado, K. A.", "Arkema, K. K.", "Bratman, G. N.", "Brauman, K. A.", "Finlay, J. C."],
        "authors_nature": "Keeler, B. L. et al.",
        "first_author_surname": "Keeler",
        "title": "Social-ecological and technological factors moderate the value of urban nature",
        "journal": "Nature Sustainability",
        "tier": "Nature冠名子刊",
        "year": 2019,
        "volume": "2",
        "pages": "29-38",
        "doi": "10.1038/s41893-018-0202-1",
        "pillar": "Social-Ecological-Technological & NbS",
        "core_method": "Multi-factor moderation analysis of urban ecosystem services across SETS dimensions",
        "limitation": "Static ecosystem valuation without nonlinear saturation under compound extreme events"
    },
    {
        "id": 32,
        "bib_key": "Lund2019NatSust",
        "authors_list": ["Lund, N. S. V.", "Borup, M.", "Madsen, H.", "Mark, O.", "Arnbjerg-Nielsen, K.", "Mikkelsen, P. S."],
        "authors_nature": "Lund, N. S. V. et al.",
        "first_author_surname": "Lund",
        "title": "Integrated stormwater inflow control for sewers and green structures in urban landscapes",
        "journal": "Nature Sustainability",
        "tier": "Nature冠名子刊",
        "year": 2019,
        "volume": "2",
        "pages": "1003-1010",
        "doi": "10.1038/s41893-019-0392-1",
        "pillar": "Social-Ecological-Technological & NbS",
        "core_method": "Model predictive real-time control integrating green detention and grey sewer networks",
        "limitation": "Hydrological control only; neglects cross-sector transit/energy cascades and equity"
    },
    {
        "id": 33,
        "bib_key": "Eggimann2022NatSust",
        "authors_list": ["Eggimann, S."],
        "authors_nature": "Eggimann, S.",
        "first_author_surname": "Eggimann",
        "title": "The potential of implementing superblocks for multifunctional street use in cities",
        "journal": "Nature Sustainability",
        "tier": "Nature冠名子刊",
        "year": 2022,
        "volume": "5",
        "pages": "406-414",
        "doi": "10.1038/s41893-022-00855-2",
        "pillar": "Social-Ecological-Technological & NbS",
        "core_method": "Street-graph morphological identification of urban superblock greening potential",
        "limitation": "Static geometric potential without dynamic traffic rerouting or disaster cascade testing"
    },
    {
        "id": 34,
        "bib_key": "Yu2025NatWater",
        "authors_list": ["Yu, K."],
        "authors_nature": "Yu, K.",
        "first_author_surname": "Yu",
        "title": "To solve climate change, we need to restore our Sponge Planet",
        "journal": "Nature Water",
        "tier": "Nature冠名子刊",
        "year": 2025,
        "volume": "3",
        "pages": "4-6",
        "doi": "10.1038/s44221-024-00355-x",
        "pillar": "Social-Ecological-Technological & NbS",
        "core_method": "Water-centric ecological sponge infrastructure paradigm for flood and heat buffering",
        "limitation": "High-level landscape synthesis lacking network-spectral sizing criteria against hysteresis"
    },
    {
        "id": 35,
        "bib_key": "Wing2022NCC",
        "authors_list": ["Wing, O. E. J.", "Lehman, W.", "Bates, P. D.", "Sampson, C. C.", "Quinn, N.", "Smith, A. M.", "Neal, J. C.", "Porter, J. R.", "Kousky, C."],
        "authors_nature": "Wing, O. E. J. et al.",
        "first_author_surname": "Wing",
        "title": "Inequitable patterns of US flood risk in the Anthropocene",
        "journal": "Nature Climate Change",
        "tier": "Nature冠名子刊",
        "year": 2022,
        "volume": "12",
        "pages": "156-162",
        "doi": "10.1038/s41558-021-01265-6",
        "pillar": "Socioeconomic Equity & Recovery",
        "core_method": "High-resolution national flood risk mapping coupled with demographic census tracts",
        "limitation": "Static asset damage inequality rather than post-event service accessibility recovery"
    },
    {
        "id": 36,
        "bib_key": "Sanders2023NatSust",
        "authors_list": ["Sanders, B. F.", "Schubert, J. E.", "Kahl, D. T.", "Mach, K. J.", "Brady, D.", "AghaKouchak, A.", "Forman, F.", "Matthew, R. A.", "Ulibarri, N.", "Davis, S. J."],
        "authors_nature": "Sanders, B. F. et al.",
        "first_author_surname": "Sanders",
        "title": "Large and inequitable flood risks in Los Angeles, California",
        "journal": "Nature Sustainability",
        "tier": "Nature冠名子刊",
        "year": 2023,
        "volume": "6",
        "pages": "47-57",
        "doi": "10.1038/s41893-022-00977-7",
        "pillar": "Socioeconomic Equity & Recovery",
        "core_method": "Fine-scale pluvial-fluvial-coastal hydrodynamic modeling with socio-racial equity audit",
        "limitation": "Hazard exposure mapping without dynamical infrastructure repair optimization"
    },
    {
        "id": 37,
        "bib_key": "Hsu2021NatCommun",
        "authors_list": ["Hsu, A.", "Sheriff, G.", "Chakraborty, T.", "Manya, D."],
        "authors_nature": "Hsu, A., Sheriff, G., Chakraborty, T. & Manya, D.",
        "first_author_surname": "Hsu",
        "title": "Disproportionate exposure to urban heat island intensity across major US cities",
        "journal": "Nature Communications",
        "tier": "Nature冠名子刊",
        "year": 2021,
        "volume": "12",
        "pages": "2721",
        "doi": "10.1038/s41467-021-22799-5",
        "pillar": "Socioeconomic Equity & Recovery",
        "core_method": "Satellite land-surface temperature paired with census income across 175 US cities",
        "limitation": "Static thermal disparity without dynamic coupling to power-transit disruptions"
    },
    {
        "id": 38,
        "bib_key": "Mazzone2023NatSust",
        "authors_list": ["Mazzone, A.", "De Cian, E.", "Falchetta, G.", "Jani, A.", "Mistry, M. N.", "Khosla, R."],
        "authors_nature": "Mazzone, A. et al.",
        "first_author_surname": "Mazzone",
        "title": "Understanding systemic cooling poverty",
        "journal": "Nature Sustainability",
        "tier": "Nature冠名子刊",
        "year": 2023,
        "volume": "6",
        "pages": "1533-1541",
        "doi": "10.1038/s41893-023-01221-6",
        "pillar": "Socioeconomic Equity & Recovery",
        "core_method": "Multidimensional thermal deprivation index uniting passive green-blue infrastructure and energy access",
        "limitation": "Cross-sectional index lacking dynamical cascade or intervention feedback"
    },
    {
        "id": 39,
        "bib_key": "Hong2021NatCommun",
        "authors_list": ["Hong, B.", "Bonczak, B. J.", "Gupta, A.", "Kontokosta, C. E."],
        "authors_nature": "Hong, B., Bonczak, B. J., Gupta, A. & Kontokosta, C. E.",
        "first_author_surname": "Hong",
        "title": "Measuring inequality in community resilience to natural disasters using large-scale mobility data",
        "journal": "Nature Communications",
        "tier": "Nature冠名子刊",
        "year": 2021,
        "volume": "12",
        "pages": "1870",
        "doi": "10.1038/s41467-021-22160-w",
        "pillar": "Socioeconomic Equity & Recovery",
        "core_method": "Empirical Hurricane Harvey geolocation analysis quantifying recovery disparity across neighborhoods",
        "limitation": "Descriptive post-hoc measurement without mechanistic bifurcation theory or dispatch control"
    },
    {
        "id": 40,
        "bib_key": "Moro2021NatCommun",
        "authors_list": ["Moro, E.", "Calacci, D.", "Dong, X.", "Pentland, A."],
        "authors_nature": "Moro, E., Calacci, D., Dong, X. & Pentland, A.",
        "first_author_surname": "Moro",
        "title": "Mobility patterns are associated with experienced income segregation in large US cities",
        "journal": "Nature Communications",
        "tier": "Nature冠名子刊",
        "year": 2021,
        "volume": "12",
        "pages": "4633",
        "doi": "10.1038/s41467-021-24899-8",
        "pillar": "Socioeconomic Equity & Recovery",
        "core_method": "Large-scale place-visitation bipartite network segregation metrics",
        "limitation": "Normal-time experienced segregation rather than emergency lifeline deprivation"
    },
    {
        "id": 41,
        "bib_key": "Testi2024NatCities",
        "authors_list": ["Testi, I.", "Wang, A.", "Paul, S.", "Mora, S.", "Walker, E. D.", "Nyhan, M. M.", "Duarte, F.", "Santi, P.", "Ratti, C."],
        "authors_nature": "Testi, I. et al.",
        "first_author_surname": "Testi",
        "title": "Big mobility data reveals hyperlocal air pollution exposure disparities in the Bronx, New York",
        "journal": "Nature Cities",
        "tier": "Nature冠名子刊",
        "year": 2024,
        "volume": "1",
        "pages": "512-521",
        "doi": "10.1038/s44284-024-00093-x",
        "pillar": "Socioeconomic Equity & Recovery",
        "core_method": "Hyperlocal mobile sensor + origin-destination mobility exposure coupling",
        "limitation": "Chronic environmental exposure assessment without acute shock recovery dynamics"
    },
    {
        "id": 42,
        "bib_key": "Zhang2025NatCities",
        "authors_list": ["Zhang, Y.", "Wang, D.", "Liu, Y.", "Li, Y."],
        "authors_nature": "Zhang, Y. et al.",
        "first_author_surname": "Zhang",
        "title": "Urban food delivery services as extreme heat adaptation",
        "journal": "Nature Cities",
        "tier": "Nature冠名子刊",
        "year": 2025,
        "volume": "2",
        "pages": "170-179",
        "doi": "10.1038/s44284-024-00172-z",
        "pillar": "Socioeconomic Equity & Recovery",
        "core_method": "Behavioral mobility substitution analysis during urban extreme heatwaves",
        "limitation": "Focuses on behavioral substitution without modeling underlying grid/transit failure"
    },
    {
        "id": 43,
        "bib_key": "Scheffer2009Nature",
        "authors_list": ["Scheffer, M.", "Bascompte, J.", "Brock, W. A.", "Brovkin, V.", "Carpenter, S. R.", "Dakos, V.", "Held, H.", "van Nes, E. H.", "Rietkerk, M.", "Sugihara, G."],
        "authors_nature": "Scheffer, M. et al.",
        "first_author_surname": "Scheffer",
        "title": "Early-warning signals for critical transitions",
        "journal": "Nature",
        "tier": "Nature正刊",
        "year": 2009,
        "volume": "461",
        "pages": "53-59",
        "doi": "10.1038/nature08227",
        "pillar": "Tipping Points, Early Warning & Control",
        "core_method": "Critical slowing down (lag-1 autocorrelation and variance) prior to fold bifurcations",
        "limitation": "Univariate temporal indicators degrade under high urban sensor noise without spatial-spectral fusion"
    },
    {
        "id": 44,
        "bib_key": "Majdandzic2014NatPhys",
        "authors_list": ["Majdandzic, A.", "Podobnik, B.", "Buldyrev, S. V.", "Kenett, D. Y.", "Havlin, S.", "Stanley, H. E."],
        "authors_nature": "Majdandzic, A. et al.",
        "first_author_surname": "Majdandzic",
        "title": "Spontaneous recovery in dynamical networks",
        "journal": "Nature Physics",
        "tier": "Nature冠名子刊",
        "year": 2014,
        "volume": "10",
        "pages": "34-38",
        "doi": "10.1038/nphys2819",
        "pillar": "Tipping Points, Early Warning & Control",
        "core_method": "Stochastic failure-recovery hysteresis phase switching in dynamical networks",
        "limitation": "Lacks explicit budget-constrained control or urban accessibility fairness constraints"
    },
    {
        "id": 45,
        "bib_key": "Liu2011Nature",
        "authors_list": ["Liu, Y.-Y.", "Slotine, J.-J.", "Barabási, A.-L."],
        "authors_nature": "Liu, Y.-Y., Slotine, J.-J. & Barabási, A.-L.",
        "first_author_surname": "Liu",
        "title": "Controllability of complex networks",
        "journal": "Nature",
        "tier": "Nature正刊",
        "year": 2011,
        "volume": "473",
        "pages": "167-173",
        "doi": "10.1038/nature10011",
        "pillar": "Tipping Points, Early Warning & Control",
        "core_method": "Structural Kalman controllability via maximum matching driver node identification",
        "limitation": "Linearized structural controllability inadequate for nonlinear bistable urban collapse"
    },
    {
        "id": 46,
        "bib_key": "Sanhedrai2022NatPhys",
        "authors_list": ["Sanhedrai, H.", "Gao, J.", "Bashan, A.", "Schwartz, M.", "Havlin, S.", "Barzel, B."],
        "authors_nature": "Sanhedrai, H. et al.",
        "first_author_surname": "Sanhedrai",
        "title": "Reviving a failed network through microscopic interventions",
        "journal": "Nature Physics",
        "tier": "Nature冠名子刊",
        "year": 2022,
        "volume": "18",
        "pages": "338-349",
        "doi": "10.1038/s41567-021-01474-y",
        "pillar": "Tipping Points, Early Warning & Control",
        "core_method": "Minimal microscopic node interventions to escape failed steady states in nonlinear networks",
        "limitation": "Pairwise ecological/regulatory graphs without safety barriers, detour overload, or social equity"
    }
]

def audit_references() -> Dict:
    pass
    allowed_journals = {
        "Nature",
        "Nature Cities",
        "Nature Sustainability",
        "Nature Climate Change",
        "Nature Human Behaviour",
        "Nature Physics",
        "Nature Reviews Physics",
        "Nature Energy",
        "Nature Water",
        "Nature Communications",
    }
    scirep_hits = []
    non_nature_hits = []
    ids = []
    dois = []
    nature_main = 0
    nature_sub = 0

    for ref in REFERENCES:
        ids.append(ref["id"])
        dois.append(ref["doi"])
        j = ref["journal"]
        d = ref["doi"].lower()
        if "scientific reports" in j.lower() or "s41598" in d or "srep" in d:
            scirep_hits.append(ref["id"])
        if j not in allowed_journals or not d.startswith("10.1038/"):
            non_nature_hits.append((ref["id"], j, ref["doi"]))
        if j == "Nature":
            nature_main += 1
        else:
            nature_sub += 1

    return {
        "total_count": len(REFERENCES),
        "nature_main_count": nature_main,
        "nature_sub_count": nature_sub,
        "scirep_count": len(scirep_hits),
        "non_nature_count": len(non_nature_hits),
        "strict_seq_ok": ids == list(range(1, len(REFERENCES) + 1)),
        "unique_dois_ok": len(set(dois)) == len(REFERENCES),
        "scirep_hits": scirep_hits,
        "non_nature_hits": non_nature_hits,
    }

def export_ris(path: str) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    lines: List[str] = []
    for ref in REFERENCES:
        sp, ep = (ref["pages"].split("-") + [""])[:2]
        lines.append("TY  - JOUR")
        lines.append(f"RN  - {ref['id']}")
        for au in ref["authors_list"]:
            lines.append(f"AU  - {au}")
        lines.append(f"TI  - {ref['title']}")
        lines.append(f"JO  - {ref['journal']}")
        lines.append(f"T2  - {ref['journal']}")
        lines.append(f"PY  - {ref['year']}")
        lines.append(f"VL  - {ref['volume']}")
        lines.append(f"SP  - {sp}")
        if ep:
            lines.append(f"EP  - {ep}")
        lines.append(f"DO  - {ref['doi']}")
        lines.append(f"UR  - https://doi.org/{ref['doi']}")
        lines.append(f"KW  - {ref['pillar']}")
        lines.append("ER  - ")
        lines.append("")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

def export_bib(path: str) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    entries: List[str] = []
    for ref in REFERENCES:
        authors_bib = " and ".join(ref["authors_list"])
        entries.append(
            f"@article{{{ref['bib_key']},\n"
            f"  author  = {{{authors_bib}}},\n"
            f"  title   = {{{ref['title']}}},\n"
            f"  journal = {{{ref['journal']}}},\n"
            f"  year    = {{{ref['year']}}},\n"
            f"  volume  = {{{ref['volume']}}},\n"
            f"  pages   = {{{ref['pages']}}},\n"
            f"  doi     = {{{ref['doi']}}}\n"
            f"}}"
        )
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n\n".join(entries) + "\n")

def export_matrix_csv(path: str) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    fields = [
        "id", "bib_key", "authors_nature", "title", "journal", "tier",
        "year", "volume", "pages", "doi", "pillar", "core_method", "limitation"
    ]
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for ref in REFERENCES:
            writer.writerow({k: ref[k] for k in fields})

def format_nature_reference_line(ref: Dict) -> str:
    return (
        f"{ref['id']}. {ref['authors_nature']} {ref['title']}. "
        f"{ref['journal']} {ref['volume']}, {ref['pages']} ({ref['year']}). "
        f"https://doi.org/{ref['doi']}"
    )

if __name__ == "__main__":
    audit = audit_references()
    print("Reference Audit:", audit)
    base_dir = os.path.dirname(os.path.abspath(__file__))
    export_ris(os.path.join(base_dir, "Nature_Resilience_References.ris"))
    export_bib(os.path.join(base_dir, "references.bib"))
    lit_dir = os.path.abspath(os.path.join(base_dir, "..", "01_Literature_Review"))
    export_matrix_csv(os.path.join(lit_dir, "Nature_Literature_Matrix.csv"))
    print("Exported RIS, BIB, and Literature Matrix CSV successfully.")
