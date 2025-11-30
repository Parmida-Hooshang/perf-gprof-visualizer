#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>

/* ---------- Data structures ---------- */

typedef struct NodeInt
{
    int32_t v;
    struct NodeInt *next;
} NodeInt;

/* ---------- Linked list sorts ---------- */

static void list_split_int(NodeInt *head, NodeInt **a, NodeInt **b)
{
    NodeInt *slow = head, *fast = head ? head->next : NULL;
    while (fast && fast->next)
    {
        slow = slow->next;
        fast = fast->next->next;
    }
    *a = head;
    *b = slow ? slow->next : NULL;
    if (slow)
        slow->next = NULL;
}

static NodeInt *list_merge_int(NodeInt *a, NodeInt *b)
{
    if (!a)
        return b;
    if (!b)
        return a;

    if (a->v <= b->v)
    {
        a->next = list_merge_int(a->next, b);
        return a;
    }
    else
    {
        b->next = list_merge_int(a, b->next);
        return b;
    }
}

NodeInt *list_mergesort_int(NodeInt *head)
{
    if (!head || !head->next)
        return head;

    NodeInt *a, *b;
    list_split_int(head, &a, &b);
    a = list_mergesort_int(a);
    b = list_mergesort_int(b);
    return list_merge_int(a, b);
}

/* ---------- File I/O ---------- */

static int read_size_from_file(FILE *fp, size_t *n_out)
{
    unsigned long long n = 0ULL;
    if (fscanf(fp, "%llu", &n) != 1)
        return 1;
    if (n == 0ULL)
        return 1;
    *n_out = (size_t)n;
    return 0;
}

NodeInt *read_int_list_from_file(const char *path, size_t *n_out, int64_t *checksum_out)
{
    FILE *fp = fopen(path, "r");
    if (!fp)
    {
        fprintf(stderr, "Error: cannot open '%s'\n", path);
        return NULL;
    }

    size_t n = 0;
    if (read_size_from_file(fp, &n) != 0)
    {
        fprintf(stderr, "Error: failed to read N from '%s'\n", path);
        fclose(fp);
        return NULL;
    }

    NodeInt *head = NULL, *tail = NULL;
    int64_t sum = 0;
    for (size_t i = 0; i < n; ++i)
    {
        long long tmp;
        if (fscanf(fp, "%lld", &tmp) != 1)
        {
            fprintf(stderr, "Error: insufficient int values in '%s' (expected %zu)\n", path, n);
            NodeInt *p = head;
            while (p)
            {
                NodeInt *nx = p->next;
                free(p);
                p = nx;
            }
            fclose(fp);
            return NULL;
        }
        NodeInt *node = (NodeInt *)malloc(sizeof(NodeInt));
        if (!node)
        {
            fprintf(stderr, "Error: out of memory for list node\n");
            NodeInt *p = head;
            while (p)
            {
                NodeInt *nx = p->next;
                free(p);
                p = nx;
            }
            fclose(fp);
            return NULL;
        }
        node->v = (int32_t)tmp;
        node->next = NULL;
        sum += node->v;
        if (!head)
            head = tail = node;
        else
        {
            tail->next = node;
            tail = node;
        }
    }

    fclose(fp);
    *n_out = n;
    *checksum_out = sum;
    return head;
}

/* ---------- Verification ---------- */

int is_sorted_int_list(const NodeInt *h)
{
    if (!h)
        return 1;
    for (; h->next; h = h->next)
        if (h->v > h->next->v)
            return 0;
    return 1;
}

void free_int_list(NodeInt *h)
{
    while (h)
    {
        NodeInt *n = h->next;
        free(h);
        h = n;
    }
}

/* ---------- Output ---------- */

static void fprint_int_list_line(FILE *fp, const NodeInt *head)
{
    const NodeInt *p = head;
    while (p)
    {
        fprintf(fp, "%d", p->v);
        p = p->next;
        fputc(p ? ' ' : '\n', fp);
    }
}

static void write_file_header_and_sequence_int_list(const char *meta, const NodeInt *head)
{
    const char *path = "output.txt";
    FILE *fp = fopen(path, "w");
    if (!fp)
    {
        fprintf(stderr, "Warning: cannot open '%s' for writing; skipping output file.\n", path);
        return;
    }
    fprintf(fp, "%s\n", meta);
    fprint_int_list_line(fp, head);
    fclose(fp);
}

/* ---------- Main ---------- */

int main()
{
    const char *file_path = "list.txt";

    /* Read integers from file */
    size_t n = 0;
    int64_t checksum = 0;
    NodeInt *head = read_int_list_from_file(file_path, &n, &checksum);
    if (!head && n == 0)
        return 1;

    /* Sort using merge sort */
    head = list_mergesort_int(head);

    /* Verify the sort */
    int sorted_flag = is_sorted_int_list(head);
    if (!sorted_flag)
    {
        fprintf(stderr, "Warning: verify failed; sequence is not sorted.\n");
    }

    /* Prepare metadata */
    int32_t first = head ? head->v : 0;
    char meta[512];
    snprintf(meta, sizeof meta,
             "file=%s layout=list alg=merge type=int n=%zu checksum=%lld first=%d sorted=%d",
             file_path, n, (long long)checksum, first, sorted_flag);

    /* Print metadata to stdout */
    puts(meta);

    /* Write to output file */
    write_file_header_and_sequence_int_list(meta, head);

    /* Cleanup */
    free_int_list(head);

    return 0;
}