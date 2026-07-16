from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.db.models import Sum
from .models import LGA, Ward, PollingUnit, AnnouncedPUResult, Party
import uuid

# Create your views here.

def q1_view(request):
    lgas = LGA.objects.filter(state_id=25).order_by('lga_name')
    return render(request, 'results/q1.html', {'lgas': lgas})

def q2_view(request):
    lgas = LGA.objects.filter(state_id=25).order_by('lga_name')
    return render(request, 'results/q2.html', {'lgas': lgas})

def q3_view(request):
    if request.method == 'POST':
        selected_ward = get_object_or_404(Ward, uniqueid=request.POST.get('ward_uniqueid'))

        new_pu = PollingUnit.objects.create(
            polling_unit_id=int(uuid.uuid4().int % 10000), # Generate arbitrary PU ID
            ward_id=selected_ward.ward_id,          # legacy local column, kept for completeness
            uniquewardid=selected_ward.uniqueid,    # the column Q1's lookup actually relies on
            lga_id=selected_ward.lga_id,
            polling_unit_number=request.POST.get('pu_number'),
            polling_unit_name=request.POST.get('pu_name')
        )
        
        # Save results for each party
        ip_addr = request.META.get('REMOTE_ADDR')
        parties = Party.objects.all()
        for party in parties:
            score = request.POST.get(f"score_{party.party_id}", 0)
            if str(score).isdigit() and int(score) > 0:
                AnnouncedPUResult.objects.create(
                    polling_unit_uniqueid=str(new_pu.uniqueid),
                    party_abbreviation=party.party_id,
                    party_score=int(score),
                    entered_by_user=request.POST.get('entered_by', 'Anonymous'),
                    user_ip_address=ip_addr
                )
        return redirect('results:q1_pu_results')

    lgas = LGA.objects.filter(state_id=25).order_by('lga_name')
    parties = Party.objects.all().order_by('party_name')
    return render(request, 'results/q3.html', {'lgas': lgas, 'parties': parties})


# JSON API ENDPOINTS

def get_wards(request, lga_id):
    wards = list(Ward.objects.filter(lga_id=lga_id).values('uniqueid', 'ward_name'))
    return JsonResponse(wards, safe=False)

def get_pus(request, ward_uniqueid):
    pus = list(
        PollingUnit.objects.filter(uniquewardid=ward_uniqueid)
        .values('uniqueid', 'polling_unit_name', 'polling_unit_number')
        .order_by('polling_unit_name', 'polling_unit_number')
    )
    pu_id_strs = [str(pu['uniqueid']) for pu in pus]
    reported_pu_ids = set(
        AnnouncedPUResult.objects.filter(polling_unit_uniqueid__in=pu_id_strs)
        .values_list('polling_unit_uniqueid', flat=True)
    )

    for pu in pus:
        pu['has_results'] = str(pu['uniqueid']) in reported_pu_ids

    return JsonResponse(pus, safe=False)

def get_pu_results(request, pu_id):
    results = list(
        AnnouncedPUResult.objects.filter(polling_unit_uniqueid=pu_id)
        .values('party_abbreviation', 'party_score')
    )
    return JsonResponse({
        'has_results': bool(results),
        'results': results,
    })

def get_lga_sum(request, lga_id):
    # Find all PU uniqueids inside this LGA
    pu_ids = PollingUnit.objects.filter(lga_id=lga_id).values_list('uniqueid', flat=True)
    pu_ids_str = [str(pid) for pid in pu_ids]
    
    # Sum the party scores for those specific PUs
    results = AnnouncedPUResult.objects.filter(
        polling_unit_uniqueid__in=pu_ids_str
    ).values('party_abbreviation').annotate(
        total=Sum('party_score')
    ).order_by('-total')
    
    return JsonResponse(list(results), safe=False)
