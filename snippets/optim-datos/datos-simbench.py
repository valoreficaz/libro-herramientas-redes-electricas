# Herramientas para redes eléctricas, código del libro: Red rural de baja tensión de SimBench con sus perfiles
import simbench as sb
import pandapower as pp

net = sb.get_simbench_net("1-LV-rural1--0-sw")
print(len(net.bus), len(net.load), len(net.sgen))    # 15 nudos, 13 cargas, 4 plantas
perfiles = sb.get_absolute_values(net, profiles_instead_of_study_cases=True)
print(perfiles[("load", "p_mw")].shape)              # 35136 cuartos de hora x 13 cargas
pp.runpp(net)
print(net.res_bus.vm_pu.agg(["min", "max"]))
