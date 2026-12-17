# Export the authors' class lists from analysis_dict.jld2 (Zenodo 10.5281/zenodo.8185377):
#   list_class_dv_ordered (their class order, L/R split where their ordering file splits it) and the keys of
#   hierarchical_relative_encoding_strength (the classes with a hierarchical-model fit; Fig. 5A keeps only these).
# Usage: julia --project=<env with JLD2> export_classes.jl inputs/analysis_dict.jld2 inputs/classes_2023.json
using JLD2
a = jldopen(ARGS[1])["analysis_dict"]
hb = sort(collect(string.(keys(a["hierarchical_relative_encoding_strength"]))))
ord = [string(x) for x in a["list_class_dv_ordered"]]
q(s) = "\"" * s * "\""
open(ARGS[2], "w") do io
    println(io, "{\"hierarchical_relative_encoding_strength_keys\": [", join(q.(hb), ","), "],")
    println(io, " \"list_class_dv_ordered\": [", join(q.(ord), ","), "]}")
end
println(length(hb), " fitted classes; ", length(ord), " ordered classes")
