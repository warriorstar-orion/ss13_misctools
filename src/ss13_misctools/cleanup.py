from avulto import DMM, DME


#fname = "D:/ExternalRepos/third_party/Paradise/abandoned_engi_sat_2.dmm"
fname = "D:/ExternalRepos/third_party/Paradise/_maps/map_files/RandomRuins/SpaceRuins/abandoned_engi_sat.dmm"

dme = DME.from_file('D:/ExternalRepos/third_party/Paradise/paradise.dme')
dmm = DMM.from_file(fname)

cable_typedecl = dme.typedecl('/obj/structure/cable')
default_d1 = cable_typedecl.value('d1')
default_d2 = cable_typedecl.value('d2')

for td in dmm.tiles():
    
    for idx, path in td.paths():
        if path == '/turf/simulated/floor/plating/airless':
            td.set_path(idx, '/turf/template_noop')
            td.add_path(0, '/obj/structure/lattice/catwalk')
            break

    for lattice in td.find('/obj/structure/lattice'):
        for varname in td.prefab_vars(lattice):
            td.del_prefab_var(lattice, varname)

    # for cable in td.atoms_prefixed('/obj/structure/cable'):
    #     vars = td.atom_varnames(cable)
    #     if 'icon_state' in vars:
    #         icon_state = td.atom_varvalue(cable, 'icon_state')
    #         parts = icon_state.split('-')
    #         d1 = int(parts[0])
    #         d2 = int(parts[1])
    #         td.set_value(cable, 'icon_state', f"{d1}-{d2}")
    #         if d1 != default_d1:
    #             td.set_value(cable, 'd1', d1)
    #         else:
    #             td.remove_variable(cable, 'd1')
    #         if d2 != default_d2:
    #             td.set_value(cable, 'd2', d2)
    #         else:
    #             td.remove_variable(cable, 'd2')


    # turf = td.atoms_prefixed('/turf')[0]
    # if td.turf_path() == '/turf/template_noop':
    #     varnames = td.atom_varnames(turf)
    #     for varname in varnames:
    #         print(f"{coord}: removing v={varname} from idx={turf}")
    #         td.remove_variable(turf, varname)

    # ct = len(td.atoms_prefixed('/'))
    # if not len(td.atoms_prefixed('/turf')):
    #     td.add_atom(ct - 1, '/turf/template_noop')
    # if not len(td.atoms_prefixed('/area')):
    #     td.add_atom(ct, '/area/template_noop')
    # if td.turf_path() == '/turf/space':
    #     td.set_path(td.atoms_prefixed('/turf')[0], '/turf/template_noop')
    # if td.area_path() == '/area/space':
    #     td.set_path(td.atoms_prefixed('/area')[0], '/area/template_noop')

    # for idx in td.atoms_prefixed('/'):
    #     varnames = td.atom_varnames(idx)
    #     if 'layer' in varnames:
    #         td.remove_variable(idx, 'layer')

    # if cables := td.atoms_prefixed('/obj/structure/cable'):
    #     for cable in cables:
    #         if td.atom_path(cable) != '/obj/structure/cable/yellow':
    #             td.remove_variable(cable, 'color')

    


dmm.save_to(fname)