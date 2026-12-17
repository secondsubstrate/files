# Export the authors' 2023 NeuroPAL labels (dict_neuropal_label.jld2, Zenodo 10.5281/zenodo.8185377) to JSON.
# Usage: julia --project=<env with JLD2 0.4.53> export_labels.jl inputs/dict_neuropal_label.jld2 inputs/labels_2023.json
# Output: {uid: {class: [ {label, neuron_class, LR, DV, region, roi_id, confidence}, ... ]}} (the second element of
# each recording's tuple, which the authors' get_list_match_dict reads). No other package than JLD2 is used.
using JLD2

jstr(s) = "\"" * replace(string(s), "\\" => "\\\\", "\"" => "\\\"") * "\""
jval(v::AbstractString) = jstr(v)
jval(v::Real) = isnan(v) ? "null" : string(v)
jval(::Missing) = "null"
jval(::Nothing) = "null"
jval(v::AbstractVector) = "[" * join(jval.(v), ",") * "]"
jval(v::AbstractDict) = "{" * join([jstr(k) * ":" * jval(v[k]) for k in sort(collect(keys(v)), by=string)], ",") * "}"

x = load(ARGS[1])["dict_neuropal_label"]
open(ARGS[2], "w") do io
    print(io, "{")
    for (i, uid) in enumerate(sort(collect(keys(x))))
        i > 1 && print(io, ",\n")
        print(io, jstr(uid), ":", jval(x[uid][2]))
    end
    println(io, "}")
end
println("exported ", length(x), " recordings")
