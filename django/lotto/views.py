from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.utils import timezone

from .models import Round, WinningNumber, Ticket, TicketLine
from .utils import generate_numbers, calc_rank


def admin_required(view_func):
    @login_required
    def wrapper(request, *args, **kwargs):
        if not request.user.is_admin:
            return HttpResponseForbidden('관리자만 접근할 수 있습니다.')
        return view_func(request, *args, **kwargs)
    return wrapper


@login_required
def index(request):
    current_round = Round.objects.filter(status='open').first()
    recent_rounds_qs = Round.objects.filter(status='drawn').select_related('winning_number')[:5]

    recent_rounds = []
    for r in recent_rounds_qs:
        entry = {'round': r}
        if hasattr(r, 'winning_number'):
            try:
                w = r.winning_number
                entry['winning_nums'] = sorted([w.num1, w.num2, w.num3, w.num4, w.num5, w.num6])
                entry['bonus'] = w.bonus
            except Exception:
                entry['winning_nums'] = []
                entry['bonus'] = None
        else:
            entry['winning_nums'] = []
            entry['bonus'] = None
        recent_rounds.append(entry)

    return render(request, 'lotto/index.html', {
        'current_round': current_round,
        'recent_rounds': recent_rounds,
    })


@login_required
def purchase(request):
    current_round = Round.objects.filter(status='open').first()
    if not current_round:
        return render(request, 'lotto/purchase.html', {
            'error': '현재 진행 중인 회차가 없습니다.',
            'current_round': None,
        })

    if request.method == 'POST':
        purchase_type = request.POST.get('purchase_type', 'auto')
        ticket = Ticket.objects.create(
            user=request.user,
            round=current_round,
            purchase_type=purchase_type,
        )

        if purchase_type == 'auto':
            numbers, bonus = generate_numbers()
            TicketLine.objects.create(
                ticket=ticket,
                num1=numbers[0], num2=numbers[1], num3=numbers[2],
                num4=numbers[3], num5=numbers[4], num6=numbers[5],
            )
        else:
            nums = []
            for i in range(1, 7):
                val = request.POST.get(f'num{i}')
                if val:
                    nums.append(int(val))
            if len(nums) == 6 and len(set(nums)) == 6:
                nums = sorted(nums)
                TicketLine.objects.create(
                    ticket=ticket,
                    num1=nums[0], num2=nums[1], num3=nums[2],
                    num4=nums[3], num5=nums[4], num6=nums[5],
                )
            else:
                ticket.delete()
                return render(request, 'lotto/purchase.html', {
                    'error': '번호를 정확히 6개 선택해주세요.',
                    'current_round': current_round,
                })

        return redirect('lotto:my_tickets')

    return render(request, 'lotto/purchase.html', {'current_round': current_round})


@login_required
def my_tickets(request):
    tickets = Ticket.objects.filter(user=request.user).prefetch_related('lines', 'round').order_by('-purchased_at')
    return render(request, 'lotto/my_tickets.html', {'tickets': tickets})


@login_required
def check_result(request, ticket_id):
    ticket = get_object_or_404(Ticket, id=ticket_id, user=request.user)
    round_obj = ticket.round

    winning = None
    if round_obj.status == 'drawn':
        try:
            winning = round_obj.winning_number
        except WinningNumber.DoesNotExist:
            pass

    lines_data = []
    for line in ticket.lines.all():
        if winning and not line.is_checked:
            win_set = winning.as_set()
            line_set = line.as_set()
            line.rank = calc_rank(line_set, win_set, winning.bonus)
            line.is_checked = True
            line.save()

        line_numbers = line.as_list()
        matched = set()
        bonus_matched = False
        if winning:
            win_set = winning.as_set()
            matched = line.as_set() & win_set
            bonus_matched = winning.bonus in line.as_set()

        lines_data.append({
            'line': line,
            'numbers': line_numbers,
            'matched': matched,
            'matched_count': len(matched),
            'bonus_matched': bonus_matched,
        })

    winning_nums = None
    if winning:
        winning_nums = sorted([winning.num1, winning.num2, winning.num3, winning.num4, winning.num5, winning.num6])

    return render(request, 'lotto/result.html', {
        'ticket': ticket,
        'round': round_obj,
        'winning': winning,
        'winning_nums': winning_nums,
        'lines_data': lines_data,
    })


@admin_required
def admin_dashboard(request):
    if request.method == 'POST':
        round_number = request.POST.get('round_number')
        draw_date = request.POST.get('draw_date')
        if round_number and draw_date:
            Round.objects.create(round_number=round_number, draw_date=draw_date)
        return redirect('lotto:admin_dashboard')

    rounds_qs = Round.objects.prefetch_related('tickets').select_related('winning_number').all()
    rounds_data = []
    for r in rounds_qs:
        entry = {'round': r, 'ticket_count': r.tickets.count()}
        try:
            w = r.winning_number
            entry['winning_nums'] = sorted([w.num1, w.num2, w.num3, w.num4, w.num5, w.num6])
            entry['bonus'] = w.bonus
        except Exception:
            entry['winning_nums'] = None
            entry['bonus'] = None
        rounds_data.append(entry)

    return render(request, 'lotto/draw.html', {'rounds_data': rounds_data})


@admin_required
def draw(request, round_id):
    if request.method == 'POST':
        round_obj = get_object_or_404(Round, id=round_id)
        if round_obj.status == 'open':
            numbers, bonus = generate_numbers()
            WinningNumber.objects.create(
                round=round_obj,
                num1=numbers[0], num2=numbers[1], num3=numbers[2],
                num4=numbers[3], num5=numbers[4], num6=numbers[5],
                bonus=bonus,
            )
            round_obj.status = 'drawn'
            round_obj.save()
    return redirect('lotto:admin_dashboard')


@admin_required
def sales(request):
    tickets = Ticket.objects.select_related('user', 'round').order_by('-purchased_at')
    return render(request, 'lotto/sales.html', {'tickets': tickets})


@admin_required
def winners(request):
    round_id = request.GET.get('round_id')
    rounds = Round.objects.filter(status='drawn')

    winning_lines = TicketLine.objects.filter(rank__gt=0).select_related('ticket__user', 'ticket__round')
    if round_id:
        winning_lines = winning_lines.filter(ticket__round_id=round_id)

    return render(request, 'lotto/winners.html', {
        'winning_lines': winning_lines,
        'rounds': rounds,
        'selected_round_id': int(round_id) if round_id else None,
    })
